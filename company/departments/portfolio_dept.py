import sqlite3
import datetime
from company.departments.base import BaseDepartment
from company.config.settings import settings

class PortfolioDepartment(BaseDepartment):
    def __init__(self):
        super().__init__("Portfolio_Dept")

    async def on_start(self):
        self.subscribe("Portfolio Updated", self.on_portfolio_updated)

    async def on_portfolio_updated(self, event):
        self.logger.info("Portfolio Updated received. Synced portfolio stats.", log_type="portfolio")
        conn = sqlite3.connect(settings.DATABASE_PATH, timeout=30.0)
        conn.execute("PRAGMA journal_mode=WAL;")
        cursor = conn.cursor()
        cursor.execute("SELECT asset, balance, allocated FROM portfolios")
        rows = cursor.fetchall()
        for row in rows:
            self.logger.info(f"Asset: {row[0]} | Balance: {row[1]:.2f} | Allocated: {row[2]:.2f}", log_type="portfolio")
        conn.close()
