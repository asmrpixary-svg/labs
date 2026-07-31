import asyncio
import logging
import sqlite3
import datetime
from typing import Optional
from company.config.settings import settings

active_websocket_callbacks = []

class DepartmentLogger:
    def __init__(self, department_name: str, db_path: Optional[str] = None):
        self.department_name = department_name
        self.db_path = db_path or settings.DATABASE_PATH

        self.logger = logging.getLogger(department_name)
        self.logger.setLevel(logging.INFO)
        if not self.logger.handlers:
            ch = logging.StreamHandler()
            formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
            ch.setFormatter(formatter)
            self.logger.addHandler(ch)

    def log(self, level: str, message: str, log_type: str = "system"):
        timestamp = datetime.datetime.utcnow().isoformat()
        getattr(self.logger, level.lower(), self.logger.info)(message)

        conn = None
        try:
            # Using timeout=1.0 for logs to prevent any database blocks from delaying the Event Bus!
            conn = sqlite3.connect(self.db_path, timeout=1.0)
            conn.execute("PRAGMA journal_mode=WAL;")
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO system_logs (department, log_level, message, log_type, timestamp)
                VALUES (?, ?, ?, ?, ?)
            """, (self.department_name, level.upper(), message, log_type, timestamp))
            conn.commit()
        except Exception as e:
            self.logger.warning(f"Failed to persist log to DB: {e}")
        finally:
            if conn:
                try:
                    conn.close()
                except Exception:
                    pass

        log_payload = {
            "timestamp": timestamp,
            "department": self.department_name,
            "level": level.upper(),
            "message": message,
            "type": log_type
        }
        for cb in active_websocket_callbacks:
            try:
                loop = asyncio.get_event_loop()
                if loop.is_running():
                    loop.create_task(cb(log_payload))
                else:
                    asyncio.run(cb(log_payload))
            except Exception:
                pass

    def info(self, message: str, log_type: str = "system"):
        self.log("INFO", message, log_type)

    def error(self, message: str, log_type: str = "system"):
        self.log("ERROR", message, log_type)

    def warning(self, message: str, log_type: str = "system"):
        self.log("WARNING", message, log_type)
