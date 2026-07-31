import sqlite3
import datetime
from company.departments.base import BaseDepartment
from company.config.settings import settings

class RiskDepartment(BaseDepartment):
    def __init__(self):
        super().__init__("Risk_Dept")

    async def on_start(self):
        self.subscribe("Strategy Triggered", self.on_strategy_triggered)

    async def on_strategy_triggered(self, event):
        self.logger.info("Strategy Triggered event received. Performing risk checks...", log_type="risk")
        data = event.data
        symbol = data.get("symbol")
        direction = data.get("direction")
        strategy_name = data.get("strategy_name")
        timestamp = datetime.datetime.utcnow().isoformat()

        conn = None
        position_size = 0.0
        allowed_leverage = 5

        try:
            conn = sqlite3.connect(settings.DATABASE_PATH, timeout=30.0)
            conn.execute("PRAGMA journal_mode=WAL;")
            cursor = conn.cursor()
            cursor.execute("SELECT balance, allocated FROM portfolios WHERE asset = 'USDT' LIMIT 1")
            row = cursor.fetchone()
            if not row:
                cursor.execute("""
                    INSERT INTO portfolios (asset, balance, allocated, timestamp)
                    VALUES ('USDT', 10000.0, 0.0, ?)
                """, (timestamp,))
                balance, allocated = 10000.0, 0.0
            else:
                balance, allocated = row[0], row[1]
            max_risk_pct = 0.05
            available_balance = balance - allocated
            position_size = available_balance * max_risk_pct * allowed_leverage
            cursor.execute("""
                INSERT INTO risks (risk_param, risk_value, timestamp)
                VALUES (?, ?, ?)
            """, (f"{symbol}_max_exposure", position_size, timestamp))
            conn.commit()
        except Exception as e:
            self.logger.error(f"Error performing risk checks: {e}")
        finally:
            if conn:
                try:
                    conn.close()
                except Exception:
                    pass

        if position_size > 10.0:
            self.logger.info(f"Risk Approved for {symbol} {direction}. Approved Size: {position_size:.2f} USDT, Leverage: {allowed_leverage}x", log_type="risk")
            await self.publish("Risk Approved", {
                "symbol": symbol,
                "direction": direction,
                "strategy_name": strategy_name,
                "position_size": position_size,
                "leverage": allowed_leverage,
                "timestamp": timestamp
            })
        else:
            self.logger.warning(f"Risk REJECTED for {symbol} due to insufficient available funds or small size.", log_type="risk")
