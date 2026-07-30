import asyncio
import random
import datetime
import sqlite3
from company.departments.base import BaseDepartment
from company.config.settings import settings

class NewsDepartment(BaseDepartment):
    def __init__(self):
        super().__init__("News_Dept")

    async def on_start(self):
        self.loop_task = asyncio.create_task(self.run_news_loop())

    async def on_stop(self):
        if hasattr(self, 'loop_task'):
            self.loop_task.cancel()

    async def run_news_loop(self):
        try:
            while self.is_running:
                timestamp = datetime.datetime.utcnow().isoformat()
                headline = random.choice([
                    "Fed holds interest rates steady amid strong economic growth.",
                    "Binance announces new futures trading pairs.",
                    "US SEC approves options trading on spot Bitcoin ETFs."
                ])
                sentiment = random.choice(["BULLISH", "NEUTRAL", "BEARISH"])
                conn = sqlite3.connect(settings.DATABASE_PATH, timeout=30.0)
                conn.execute("PRAGMA journal_mode=WAL;")
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT INTO news_feed (title, sentiment, source, timestamp)
                    VALUES (?, ?, ?, ?)
                """, (headline, sentiment, "Reuters", timestamp))
                conn.commit()
                conn.close()
                self.logger.info(f"News Published: {headline}", log_type="news")
                await asyncio.sleep(15)
        except asyncio.CancelledError:
            pass
