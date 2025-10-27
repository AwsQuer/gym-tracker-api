import os
from datetime import datetime, timezone
from typing import Optional

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field, constr
from psycopg2.extras import RealDictCursor
import psycopg2
from dotenv import load_dotenv

# 1️⃣ Cargar variables del archivo .env
load_dotenv()
DB_URL = os.getenv("DB_URL")
if not DB_URL:
    raise RuntimeError("Falta DB_URL en .env")

# 2️⃣ Inicializar la aplicación
app = FastAPI(title="Gym Tracker API", version="1.0.0")

# 3️⃣ Conexión con la base de datos
def get_conn():
    return psycopg2.connect(DB_URL, cursor_factory=RealDictCursor)

# 4️⃣ Crear la tabla workouts si no existe
def init_db():
    sql = """
    CREATE TABLE IF NOT EXISTS workouts (
        id SERIAL PRIMARY KEY,
        exercise TEXT NOT NULL,
        weight REAL NOT NULL,
        reps INT NOT NULL,
        sets INT NOT NULL,
        rpe REAL,
        notes TEXT,
        created_at TIMESTAMPTZ NOT NULL DEFAULT now()
    );
    """
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(sql)
            conn.commit()

# 5️⃣ Modelo de entrada para los entrenamientos
class WorkoutIn(BaseModel):
    exercise: constr(strip_whitespace=True, min_length=2, max_length=100)
    weight: float = Field(gt=0, description="Peso en kg")
    reps: int = Field(gt=0, le=50)
    sets: int = Field(gt=0, le=20)
    rpe: Optional[float] = Field(default=None, ge=1, le=10)
    notes: Optional[constr(max_length=300)] = None

# 6️⃣ Crear tabla al iniciar la app
@app.on_event("startup")
def on_startup():
    init_db()

# 7️⃣ Endpoint principal
@app.get("/")
def root():
    return {"message": "Gym API activa 💪", "utc": datetime.now(timezone.utc).isoformat()}

# 8️⃣ Endpoint para añadir entrenamientos
@app.post("/add_workout")
def add_workout(w: WorkoutIn):
    sql = """
    INSERT INTO workouts (exercise, weight, reps, sets, rpe, notes)
    VALUES (%s, %s, %s, %s, %s, %s)
    RETURNING id, created_at;
    """
    try:
        with get_conn() as conn:
            with conn.cursor() as cur:
                cur.execute(sql, (w.exercise, w.weight, w.reps, w.sets, w.rpe, w.notes))
                row = cur.fetchone()
                conn.commit()
        return {"status": "ok", "id": row["id"], "created_at": row["created_at"]}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# 9️⃣ Endpoint para listar entrenamientos
@app.get("/workouts")
def list_workouts(limit: int = 20):
    sql = """
    SELECT id, exercise, weight, reps, sets, rpe, notes, created_at
    FROM workouts
    ORDER BY created_at DESC
    LIMIT %s;
    """
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(sql, (limit,))
            rows = cur.fetchall()
    return {"items": rows}
