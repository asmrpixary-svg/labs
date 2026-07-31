import asyncio
import datetime
import sqlite3
from company.departments.base import BaseDepartment
from company.config.settings import settings

class SchedulerDepartment(BaseDepartment):
    def __init__(self):
        super().__init__("Scheduler_Dept")

    async def on_start(self):
        self.loop_task = asyncio.create_task(self.run_scheduler_loop())

    async def on_stop(self):
        if hasattr(self, 'loop_task'):
            self.loop_task.cancel()

    async def run_scheduler_loop(self):
        try:
            while self.is_running:
                timestamp = datetime.datetime.utcnow().isoformat()
                conn = sqlite3.connect(settings.DATABASE_PATH, timeout=30.0)
                conn.execute("PRAGMA journal_mode=WAL;")
                cursor = conn.cursor()
                cursor.execute("SELECT id FROM scheduler_jobs WHERE job_name = 'DailyCleanup' LIMIT 1")
                if not cursor.fetchone():
                    cursor.execute("""
                        INSERT INTO scheduler_jobs (job_name, interval_sec, last_run, timestamp)
                        VALUES ('DailyCleanup', 86400, ?, ?)
                    """, (timestamp, timestamp))
                    conn.commit()
                conn.close()
                self.logger.info("Scheduler checked active jobs.", log_type="scheduler")
                await asyncio.sleep(20)
        except asyncio.CancelledError:
            pass
