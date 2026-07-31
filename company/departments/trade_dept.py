import sqlite3
import datetime
import random
import asyncio
from company.departments.base import BaseDepartment
from company.config.settings import settings

class TradeDepartment(BaseDepartment):
    def __init__(self):
        super().__init__("Trade_Dept")
        self.open_symbols = set()

    async def on_start(self):
        self.subscribe("Risk Approved", self.on_risk_approved)
        self.open_symbols.clear()

    async def on_risk_approved(self, event):
        data = event.data
        symbol = data.get("symbol")
        direction = data.get("direction")
        strategy_name = data.get("strategy_name")
        position_size = data.get("position_size")
        leverage = data.get("leverage")
        timestamp = datetime.datetime.utcnow().isoformat()

        # 1. Regulation: Prevent multiple concurrent trades on the same symbol
        if symbol in self.open_symbols:
            self.logger.warning(f"Trade REJECTED for {symbol}: Position already open for this symbol.", log_type="trade")
            return

        # 2. Regulation: Limit maximum concurrent open trades to 3 to manage risk and protect the $100 budget
        if len(self.open_symbols) >= 3:
            self.logger.warning(f"Trade REJECTED for {symbol}: Maximum limit of 3 concurrent active trades reached.", log_type="trade")
            return

        self.open_symbols.add(symbol)
        self.logger.info(f"Risk Approved event received. Executing order for {symbol}...", log_type="trade")

        conn = None
        entry_price = 100.0
        trade_id = None

        try:
            conn = sqlite3.connect(settings.DATABASE_PATH, timeout=30.0)
            conn.execute("PRAGMA journal_mode=WAL;")
            cursor = conn.cursor()

            # Update portfolio allocation
            cursor.execute("UPDATE portfolios SET allocated = allocated + ? WHERE asset = 'USDT'", (position_size,))

            # Fetch actual latest price for this symbol from market_data
            cursor.execute("SELECT price FROM market_data WHERE symbol = ? ORDER BY id DESC LIMIT 1", (symbol,))
            row = cursor.fetchone()
            entry_price = round(row[0], 4) if row else round(100.0 + random.random() * 50.0, 4)

            # Insert trade with actual entry price and open status
            cursor.execute("""
                INSERT INTO trades (symbol, direction, entry_price, exit_price, amount, pnl, commission, status, strategy_name, timestamp)
                VALUES (?, ?, ?, NULL, ?, NULL, NULL, 'OPEN', ?, ?)
            """, (symbol, direction, entry_price, position_size, strategy_name, timestamp))
            trade_id = cursor.lastrowid
            conn.commit()
        except Exception as e:
            self.logger.error(f"Error executing trade opening in DB: {e}")
            if symbol in self.open_symbols:
                self.open_symbols.remove(symbol)
            return
        finally:
            if conn:
                try:
                    conn.close()
                except Exception:
                    pass

        if trade_id:
            self.logger.info(f"TRADE OPENED: ID {trade_id} for {symbol} {direction} size {position_size:.2f} USDT at price {entry_price} (VADELİ 5x)", log_type="trade")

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
        # 3. Increase trade duration to 10 seconds to make the active trade phase realistic and watchable on the dashboard!
        await asyncio.sleep(10)
        timestamp = datetime.datetime.utcnow().isoformat()

        # Highly realistic small fractional PnL (Futures fee & leverage)
        pnl_pct = (random.random() - 0.48) * 0.02  # slightly positive drift
        pnl = position_size * pnl_pct
        commission = position_size * 0.0004

        # Calculate exit price correctly using entry price and percentage change
        exit_price = round(entry_price * (1 + pnl_pct), 4) if direction == "BUY" else round(entry_price * (1 - pnl_pct), 4)

        conn = None
        try:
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
        except Exception as e:
            self.logger.error(f"Error closing trade in DB: {e}")
        finally:
            if conn:
                try:
                    conn.close()
                except Exception:
                    pass
            if symbol in self.open_symbols:
                self.open_symbols.remove(symbol)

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
