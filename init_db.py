import psycopg2
import os
from dotenv import load_dotenv

load_dotenv()
DB_URL = os.getenv("DB_URL")

sql = """
CREATE TABLE IF NOT EXISTS workouts (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  exercise TEXT NOT NULL,
  weight REAL NOT NULL,
  reps INT NOT NULL,
  sets INT NOT NULL,
  rpe REAL,
  notes TEXT,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
"""

try:
    conn = psycopg2.connect(DB_URL)
    cur = conn.cursor()
    cur.execute(sql)
    conn.commit()
    print("✅ Tabla 'workouts' lista o ya existente.")
    cur.close()
    conn.close()
except Exception as e:
    print("❌ Error al crear la tabla:", e)
