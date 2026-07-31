import sqlite3
from company.config.settings import settings

def get_db_connection():
    conn = sqlite3.connect(settings.DATABASE_PATH, timeout=30.0)
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.row_factory = sqlite3.Row
    return conn
