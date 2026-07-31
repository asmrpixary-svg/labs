import asyncio
import random
import datetime
import sqlite3
from company.departments.base import BaseDepartment
from company.config.settings import settings

class MonitoringDepartment(BaseDepartment):
    def __init__(self):
        super().__init__("Monitoring_Dept")

    async def on_start(self):
        self.loop_task = asyncio.create_task(self.run_monitoring_loop())

    async def on_stop(self):
        if hasattr(self, 'loop_task'):
            self.loop_task.cancel()

    async def run_monitoring_loop(self):
        try:
            while self.is_running:
                timestamp = datetime.datetime.utcnow().isoformat()
                cpu = round(random.uniform(5.0, 45.0), 2)
                ram = round(random.uniform(20.0, 60.0), 2)
                conn = sqlite3.connect(settings.DATABASE_PATH, timeout=30.0)
                conn.execute("PRAGMA journal_mode=WAL;")
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT INTO monitoring_stats (cpu_usage, ram_usage, timestamp)
                    VALUES (?, ?, ?)
                """, (cpu, ram, timestamp))
                conn.commit()
                conn.close()
                self.logger.info(f"System Resource Stats: CPU {cpu}%, RAM {ram}%", log_type="monitoring")
                await asyncio.sleep(10)
        except asyncio.CancelledError:
            pass
