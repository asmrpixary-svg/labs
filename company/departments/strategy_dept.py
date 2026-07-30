import sqlite3
import datetime
from company.departments.base import BaseDepartment
from company.config.settings import settings

class StrategyDepartment(BaseDepartment):
    def __init__(self):
        super().__init__("Strategy_Dept")

    async def on_start(self):
        self.subscribe("Indicators Calculated", self.on_indicators_calculated)

    async def on_indicators_calculated(self, event):
        self.logger.info("Indicators Calculated event received. Evaluating rule-based strategies...", log_type="strategy")
        indicators_data = event.data.get("indicators", {})
        timestamp = datetime.datetime.utcnow().isoformat()
        conn = sqlite3.connect(settings.DATABASE_PATH, timeout=30.0)
        conn.execute("PRAGMA journal_mode=WAL;")
        cursor = conn.cursor()
        for symbol, indicators in indicators_data.items():
            ema_val = indicators.get("ema", 0.0)
            sma_val = indicators.get("sma", 0.0)
            rsi_val = indicators.get("rsi", 50.0)
            macd_data = indicators.get("macd", {})
            macd_val = macd_data.get("macd", 0.0) if isinstance(macd_data, dict) else 0.0

            cursor.execute("SELECT priority, is_active FROM strategies WHERE strategy_name = 'Bullish_EMA_RSI' LIMIT 1")
            row = cursor.fetchone()
            if row:
                priority, is_active = row[0], row[1]
            else:
                cursor.execute("""
                    INSERT INTO strategies (strategy_name, is_active, priority, win_rate, timestamp)
                    VALUES ('Bullish_EMA_RSI', 1, 1.0, 0.0, ?)
                """, (timestamp,))
                priority, is_active = 1.0, 1
            if is_active:
                if ema_val > sma_val and rsi_val < 45 and macd_val > 0:
                    self.logger.info(f"STRATEGY TRIGGERED (BUY) for {symbol}: EMA({ema_val:.2f}) > SMA({sma_val:.2f}), RSI({rsi_val:.2f}) < 45", log_type="strategy")
                    await self.publish("Strategy Triggered", {
                        "symbol": symbol,
                        "direction": "BUY",
                        "strategy_name": "Bullish_EMA_RSI",
                        "priority": priority,
                        "timestamp": timestamp
                    })
                elif ema_val < sma_val and rsi_val > 55:
                    self.logger.info(f"STRATEGY TRIGGERED (SELL) for {symbol}: EMA({ema_val:.2f}) < SMA({sma_val:.2f}), RSI({rsi_val:.2f}) > 55", log_type="strategy")
                    await self.publish("Strategy Triggered", {
                        "symbol": symbol,
                        "direction": "SELL",
                        "strategy_name": "Bearish_EMA_RSI",
                        "priority": priority,
                        "timestamp": timestamp
                    })
        conn.commit()
        conn.close()
