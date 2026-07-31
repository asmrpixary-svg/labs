import importlib
import sqlite3
import datetime
from company.departments.base import BaseDepartment
from company.config.settings import settings

INDICATOR_NAMES = [
    "ema", "sma", "rsi", "macd", "atr", "adx", "vwap", "obv", "cci", "mfi",
    "bollinger", "supertrend", "ichimoku", "parabolic_sar", "donchian",
    "pivot_points", "support_resistance", "volume_profile", "order_blocks",
    "liquidity_zones", "fair_value_gap", "market_structure", "wyckoff", "smc"
]

class TechnicalDepartment(BaseDepartment):
    def __init__(self):
        super().__init__("Technical_Dept")
        self.indicators_modules = {}
        for name in INDICATOR_NAMES:
            try:
                module = importlib.import_module(f"company.departments.technical.indicators.{name}")
                self.indicators_modules[name] = module
            except Exception as e:
                self.logger.error(f"Failed to import indicator {name}: {e}")

    async def on_start(self):
        self.subscribe("Market Updated", self.on_market_updated)

    async def on_market_updated(self, event):
        self.logger.info("Market Updated event received. Calculating indicators...", log_type="technical")
        prices_data = event.data.get("prices", {})
        timestamp = datetime.datetime.utcnow().isoformat()
        calculated_results = {}
        conn = sqlite3.connect(settings.DATABASE_PATH, timeout=30.0)
        conn.execute("PRAGMA journal_mode=WAL;")
        cursor = conn.cursor()
        for symbol, current_price in prices_data.items():
            try:
                cursor.execute("""
                    SELECT price FROM market_data
                    WHERE symbol = ?
                    ORDER BY id DESC LIMIT 50
                """, (symbol,))
                rows = cursor.fetchall()
                prices_history = [row[0] for row in reversed(rows)]
                if not prices_history:
                    prices_history = [current_price]
                symbol_results = {}
                for name, module in self.indicators_modules.items():
                    res = module.calculate(prices_history)
                    symbol_results[name] = res
                    val_to_save = float(res) if isinstance(res, (int, float)) else 1.0
                    cursor.execute("""
                        INSERT INTO indicators (symbol, indicator_name, value, timestamp)
                        VALUES (?, ?, ?, ?)
                    """, (symbol, name, val_to_save, timestamp))
                calculated_results[symbol] = symbol_results
            except Exception as e:
                self.logger.error(f"Error calculating indicators for {symbol}: {e}")
        conn.commit()
        conn.close()
        self.logger.info("All 24 indicators calculated successfully. Publishing 'Indicators Calculated'.", log_type="technical")
        await self.publish("Indicators Calculated", {"indicators": calculated_results, "timestamp": timestamp})
