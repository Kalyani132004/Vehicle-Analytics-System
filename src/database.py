import psycopg2
from psycopg2.extras import RealDictCursor
from src.config import DB_CONFIG
def connect():
    if not DB_CONFIG["password"]: raise RuntimeError("Set DB_PASSWORD in .env")
    return psycopg2.connect(**DB_CONFIG)
def ensure_schema():
    sql = '''CREATE TABLE IF NOT EXISTS vehicle_events (
      id SERIAL PRIMARY KEY, vehicle_id VARCHAR(100), vehicle_type VARCHAR(50),
      vehicle_color VARCHAR(50), direction VARCHAR(20),
      event_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP)'''
    with connect() as c:
        with c.cursor() as cur: cur.execute(sql)
def insert_event(vehicle_id, vehicle_type, vehicle_color, direction):
    sql = "INSERT INTO vehicle_events (vehicle_id, vehicle_type, vehicle_color, direction) VALUES (%s,%s,%s,%s)"
    with connect() as c:
        with c.cursor() as cur: cur.execute(sql,(vehicle_id,vehicle_type,vehicle_color,direction))
def rows(sql, params=()):
    with connect() as c:
        with c.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(sql,params)
            return [dict(x) for x in cur.fetchall()]
def row(sql, params=()):
    data=rows(sql,params)
    return data[0] if data else None
