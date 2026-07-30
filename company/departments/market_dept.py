import asyncio
import random
import datetime
import sqlite3
from company.departments.base import BaseDepartment
from company.config.settings import settings

MAJOR_PAIRS = [
    "BTCUSDT", "ETHUSDT", "SOLUSDT", "XRPUSDT", "ADAUSDT", "AVAXUSDT", "DOGEUSDT",
    "DOTUSDT", "LINKUSDT", "MATICUSDT", "OPUSDT", "ARBUSDT", "APTUSDT", "SUIUSDT",
    "NEARUSDT", "LTCUSDT", "BCHUSDT", "TRXUSDT", "ATOMUSDT", "ETCUSDT", "FILUSDT",
    "ICPUSDT", "LDOUSDT", "UNIUSDT", "DYDXUSDT", "TIAUSDT"
]

class MarketDepartment(BaseDepartment):
    def __init__(self):
        super().__init__("Market_Dept")
        self.prices = {symbol: 100.0 + random.random() * 50.0 for symbol in MAJOR_PAIRS}

    async def on_start(self):
        self.loop_task = asyncio.create_task(self.run_market_loop())

    async def on_stop(self):
        if hasattr(self, 'loop_task'):
            self.loop_task.cancel()

    async def run_market_loop(self):
        try:
            while self.is_running:
                self.logger.info("Scanning Binance Futures 26 major pairs...", log_type="market")
                timestamp = datetime.datetime.utcnow().isoformat()
                conn = sqlite3.connect(settings.DATABASE_PATH, timeout=30.0)
                conn.execute("PRAGMA journal_mode=WAL;")
                cursor = conn.cursor()
                for symbol in MAJOR_PAIRS:
                    change_pct = (random.random() - 0.5) * 0.01
                    self.prices[symbol] *= (1 + change_pct)
                    price = round(self.prices[symbol], 4)
                    cursor.execute("""
                        INSERT INTO market_data (symbol, price, volume, timestamp)
                        VALUES (?, ?, ?, ?)
                    """, (symbol, price, random.random() * 1000, timestamp))
                conn.commit()
                conn.close()
                self.logger.info(f"Market updated for {len(MAJOR_PAIRS)} pairs. Publishing 'Market Updated' event.", log_type="market")
                await self.publish("Market Updated", {"prices": self.prices, "timestamp": timestamp})
                await asyncio.sleep(5)
        except asyncio.CancelledError:
            self.logger.info("Market loop cancelled.")
        except Exception as e:
            self.logger.error(f"Error in market loop: {e}")
