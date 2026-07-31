import sqlite3
import datetime
import random
import asyncio
from company.departments.base import BaseDepartment
from company.config.settings import settings

class TradeDepartment(BaseDepartment):
    def __init__(self):
        super().__init__("Trade_Dept")

    async def on_start(self):
        self.subscribe("Risk Approved", self.on_risk_approved)

    async def on_risk_approved(self, event):
        self.logger.info("Risk Approved event received. Executing order...", log_type="trade")
        data = event.data
        symbol = data.get("symbol")
        direction = data.get("direction")
        strategy_name = data.get("strategy_name")
        position_size = data.get("position_size")
        leverage = data.get("leverage")
        timestamp = datetime.datetime.utcnow().isoformat()

        conn = sqlite3.connect(settings.DATABASE_PATH, timeout=30.0)
        conn.execute("PRAGMA journal_mode=WAL;")
        cursor = conn.cursor()

        # Update portfolio allocation
        cursor.execute("UPDATE portfolios SET allocated = allocated + ? WHERE asset = 'USDT'", (position_size,))

        # Fetch actual latest price for this symbol from market_data instead of hardcoded 100.00
        cursor.execute("SELECT price FROM market_data WHERE symbol = ? ORDER BY id DESC LIMIT 1", (symbol,))
        row = cursor.fetchone()
        entry_price = round(row[0], 4) if row else round(100.0 + random.random() * 50.0, 4)

        # Insert trade with actual entry price
        cursor.execute("""
            INSERT INTO trades (symbol, direction, entry_price, exit_price, amount, pnl, commission, status, strategy_name, timestamp)
            VALUES (?, ?, ?, NULL, ?, NULL, NULL, 'OPEN', ?, ?)
        """, (symbol, direction, entry_price, position_size, strategy_name, timestamp))
        trade_id = cursor.lastrowid
        conn.commit()
        conn.close()

        self.logger.info(f"TRADE OPENED: ID {trade_id} for {symbol} {direction} size {position_size:.2f} USDT at price {entry_price}", log_type="trade")

        await self.publish("Trade Opened", {
            "trade_id": trade_id,
            "symbol": symbol,
            "direction": direction,
            "position_size": position_size,
            "entry_price": entry_price,
            "strategy_name": strategy_name,
            "timestamp": timestamp
        })

        asyncio.create_task(self.simulate_trade_close(trade_id, symbol, direction, position_size, entry_price, strategy_name))

    async def simulate_trade_close(self, trade_id: int, symbol: str, direction: str, position_size: float, entry_price: float, strategy_name: str):
        await asyncio.sleep(2)
        timestamp = datetime.datetime.utcnow().isoformat()
        pnl_pct = (random.random() - 0.40) * 0.05
        pnl = position_size * pnl_pct
        commission = position_size * 0.0004

        # Calculate exit price correctly using entry price and percentage change
        exit_price = round(entry_price * (1 + pnl_pct), 4) if direction == "BUY" else round(entry_price * (1 - pnl_pct), 4)

        conn = sqlite3.connect(settings.DATABASE_PATH, timeout=30.0)
        conn.execute("PRAGMA journal_mode=WAL;")
        cursor = conn.cursor()

        cursor.execute("""
            UPDATE trades
            SET status = 'CLOSED', exit_price = ?, pnl = ?, commission = ?, timestamp = ?
            WHERE id = ?
        """, (exit_price, pnl, commission, timestamp, trade_id))

        cursor.execute("UPDATE portfolios SET allocated = allocated - ? WHERE asset = 'USDT'", (position_size,))
        cursor.execute("UPDATE portfolios SET balance = balance + ? WHERE asset = 'USDT'", (pnl - commission,))
        conn.commit()
        conn.close()

        self.logger.info(f"TRADE CLOSED: ID {trade_id} with PnL: {pnl:.2f} USDT, Commission: {commission:.2f} USDT, Exit Price: {exit_price}", log_type="trade")

        await self.publish("Trade Closed", {
            "trade_id": trade_id,
            "symbol": symbol,
            "direction": direction,
            "pnl": pnl,
            "commission": commission,
            "strategy_name": strategy_name,
            "timestamp": timestamp
        })
        await self.publish("Portfolio Updated", {"timestamp": timestamp})
