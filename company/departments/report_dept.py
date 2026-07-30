import sqlite3
import datetime
from company.departments.base import BaseDepartment
from company.config.settings import settings

class ReportDepartment(BaseDepartment):
    def __init__(self):
        super().__init__("Report_Dept")

    async def on_start(self):
        self.subscribe("Report Generated", self.on_report_generated)

    async def on_report_generated(self, event):
        self.logger.info("Report Generated event received. Persisting report summary.", log_type="report")
        data = event.data
        strategy_name = data.get("strategy_name")
        win_rate = data.get("win_rate")
        expectancy = data.get("expectancy")
        timestamp = datetime.datetime.utcnow().isoformat()
        conn = sqlite3.connect(settings.DATABASE_PATH, timeout=30.0)
        conn.execute("PRAGMA journal_mode=WAL;")
        cursor = conn.cursor()
        report_name = f"Report_{strategy_name}"
        report_path = f"/reports/{report_name}.html"
        cursor.execute("""
            INSERT INTO reports (report_name, report_path, timestamp)
            VALUES (?, ?, ?)
        """, (report_name, report_path, timestamp))
        conn.commit()
        conn.close()
