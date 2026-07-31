import sqlite3
import datetime
from company.departments.base import BaseDepartment
from company.config.settings import settings

class EmergencyStopDepartment(BaseDepartment):
    def __init__(self):
        super().__init__("EmergencyStop_Dept")
        self.emergency_triggered = False

    async def on_start(self):
        self.subscribe("Emergency Stop Triggered", self.on_emergency_stop)

    async def on_emergency_stop(self, event):
        self.logger.warning("EMERGENCY STOP RECEIVED!", log_type="security")
        self.emergency_triggered = True
        reason = event.data.get("reason", "Unknown reason")
        triggered_by = event.data.get("triggered_by", "System Admin")
        timestamp = datetime.datetime.utcnow().isoformat()
        conn = sqlite3.connect(settings.DATABASE_PATH, timeout=30.0)
        conn.execute("PRAGMA journal_mode=WAL;")
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO emergency_stops (triggered_by, reason, status, timestamp)
            VALUES (?, ?, 'ACTIVE', ?)
        """, (triggered_by, reason, timestamp))
        cursor.execute("UPDATE strategies SET is_active = 0")
        cursor.execute("UPDATE trades SET status = 'CANCELLED' WHERE status = 'OPEN'")
        conn.commit()
        conn.close()
        self.logger.warning("All strategies have been deactivated and open trades were cancelled.", log_type="security")
