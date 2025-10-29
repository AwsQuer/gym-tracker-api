import psycopg2
import os
from dotenv import load_dotenv

load_dotenv()

DB_URL = os.getenv("DB_URL")

print("Probando conexión con:", DB_URL.split('@')[1].split('?')[0])  # muestra host sin contraseña

try:
    conn = psycopg2.connect(DB_URL)
    cur = conn.cursor()
    cur.execute("SELECT now();")
    result = cur.fetchone()
    print("✅ Conexión correcta. Hora del servidor:", result)
    cur.close()
    conn.close()
except Exception as e:
    print("❌ Error de conexión:", e)
