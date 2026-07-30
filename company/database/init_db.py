import os
import sqlite3
from company.config.settings import settings
from company.database.models import TABLE_SCHEMAS

def init_db():
    db_file = settings.DATABASE_PATH
    os.makedirs(os.path.dirname(db_file), exist_ok=True)
    conn = sqlite3.connect(db_file, timeout=30.0)
    conn.execute("PRAGMA journal_mode=WAL;")
    cursor = conn.cursor()
    for table_name, schema in TABLE_SCHEMAS.items():
        cursor.execute(schema)
    conn.commit()
    conn.close()
    print(f"Database initialized successfully at {db_file}")

if __name__ == "__main__":
    init_db()
