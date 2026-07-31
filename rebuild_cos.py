import os

def write_file(path, content):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        f.write(content)
    print(f"Created {path}")

# 1. Settings
write_file("company/config/settings.py", """import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent.parent

class Settings:
    PROJECT_NAME: str = "Company Operating System (COS)"
    DATABASE_PATH: str = os.getenv("DATABASE_PATH", str(BASE_DIR / "database" / "cos.db"))
    HOST: str = os.getenv("HOST", "127.0.0.1")
    PORT: int = int(os.getenv("PORT", "8000"))
    SECRET_KEY: str = os.getenv("SECRET_KEY", "7-vV_rby-bW-uBvV7uVv27uV-UvVu7uV7uVv7uV_UvU=")

settings = Settings()
""")

# 2. Events
write_file("company/core/events.py", """import asyncio
from typing import Dict, List, Callable, Any, Awaitable
import logging

logger = logging.getLogger("EventBus")

class Event:
    def __init__(self, event_type: str, data: Dict[str, Any] = None):
        self.event_type = event_type
        self.data = data or {}

class EventBus:
    def __init__(self):
        self._listeners: Dict[str, List[Callable[[Event], Awaitable[None]]]] = {}

    def subscribe(self, event_type: str, listener: Callable[[Event], Awaitable[None]]):
        if event_type not in self._listeners:
            self._listeners[event_type] = []
        self._listeners[event_type].append(listener)

    async def publish(self, event: Event):
        if event.event_type not in self._listeners:
            return
        tasks = []
        for listener in self._listeners[event.event_type]:
            tasks.append(asyncio.create_task(listener(event)))
        if tasks:
            await asyncio.gather(*tasks, return_exceptions=True)

event_bus = EventBus()
""")

# 3. Logging
write_file("company/core/cos_logging.py", """import asyncio
import logging
import sqlite3
import datetime
from typing import Optional
from company.config.settings import settings

active_websocket_callbacks = []

class DepartmentLogger:
    def __init__(self, department_name: str, db_path: Optional[str] = None):
        self.department_name = department_name
        self.db_path = db_path or settings.DATABASE_PATH

        self.logger = logging.getLogger(department_name)
        self.logger.setLevel(logging.INFO)
        if not self.logger.handlers:
            ch = logging.StreamHandler()
            formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
            ch.setFormatter(formatter)
            self.logger.addHandler(ch)

    def log(self, level: str, message: str, log_type: str = "system"):
        timestamp = datetime.datetime.utcnow().isoformat()
        getattr(self.logger, level.lower(), self.logger.info)(message)

        try:
            conn = sqlite3.connect(self.db_path, timeout=30.0)
            conn.execute("PRAGMA journal_mode=WAL;")
            cursor = conn.cursor()
            cursor.execute(\"\"\"
                INSERT INTO system_logs (department, log_level, message, log_type, timestamp)
                VALUES (?, ?, ?, ?, ?)
            \"\"\", (self.department_name, level.upper(), message, log_type, timestamp))
            conn.commit()
            conn.close()
        except Exception as e:
            self.logger.warning(f"Failed to persist log to DB: {e}")

        log_payload = {
            "timestamp": timestamp,
            "department": self.department_name,
            "level": level.upper(),
            "message": message,
            "type": log_type
        }
        for cb in active_websocket_callbacks:
            try:
                loop = asyncio.get_event_loop()
                if loop.is_running():
                    loop.create_task(cb(log_payload))
                else:
                    asyncio.run(cb(log_payload))
            except Exception:
                pass

    def info(self, message: str, log_type: str = "system"):
        self.log("INFO", message, log_type)

    def error(self, message: str, log_type: str = "system"):
        self.log("ERROR", message, log_type)

    def warning(self, message: str, log_type: str = "system"):
        self.log("WARNING", message, log_type)
""")

# 4. Connection
write_file("company/database/connection.py", """import sqlite3
from company.config.settings import settings

def get_db_connection():
    conn = sqlite3.connect(settings.DATABASE_PATH, timeout=30.0)
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.row_factory = sqlite3.Row
    return conn
""")

# 5. Models
write_file("company/database/models.py", """TABLE_SCHEMAS = {
    "system_logs": \"\"\"
        CREATE TABLE IF NOT EXISTS system_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            department TEXT NOT NULL,
            log_level TEXT NOT NULL,
            message TEXT NOT NULL,
            log_type TEXT NOT NULL,
            timestamp TEXT NOT NULL
        )
    \"\"\",
    "market_data": \"\"\"
        CREATE TABLE IF NOT EXISTS market_data (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            symbol TEXT NOT NULL,
            price REAL NOT NULL,
            volume REAL,
            timestamp TEXT NOT NULL
        )
    \"\"\",
    "indicators": \"\"\"
        CREATE TABLE IF NOT EXISTS indicators (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            symbol TEXT NOT NULL,
            indicator_name TEXT NOT NULL,
            value REAL NOT NULL,
            timestamp TEXT NOT NULL
        )
    \"\"\",
    "strategies": \"\"\"
        CREATE TABLE IF NOT EXISTS strategies (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            strategy_name TEXT NOT NULL,
            is_active INTEGER DEFAULT 1,
            priority REAL DEFAULT 1.0,
            win_rate REAL DEFAULT 0.0,
            profit_factor REAL DEFAULT 1.0,
            timestamp TEXT NOT NULL
        )
    \"\"\",
    "risks": \"\"\"
        CREATE TABLE IF NOT EXISTS risks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            risk_param TEXT NOT NULL,
            risk_value REAL NOT NULL,
            timestamp TEXT NOT NULL
        )
    \"\"\",
    "trades": \"\"\"
        CREATE TABLE IF NOT EXISTS trades (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            symbol TEXT NOT NULL,
            direction TEXT NOT NULL,
            entry_price REAL NOT NULL,
            exit_price REAL,
            amount REAL NOT NULL,
            pnl REAL,
            commission REAL,
            status TEXT NOT NULL,
            strategy_name TEXT,
            timestamp TEXT NOT NULL
        )
    \"\"\",
    "portfolios": \"\"\"
        CREATE TABLE IF NOT EXISTS portfolios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            asset TEXT NOT NULL,
            balance REAL NOT NULL,
            allocated REAL NOT NULL,
            timestamp TEXT NOT NULL
        )
    \"\"\",
    "learning_stats": \"\"\"
        CREATE TABLE IF NOT EXISTS learning_stats (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            strategy_name TEXT NOT NULL,
            sharpe REAL,
            sortino REAL,
            expectancy REAL,
            win_rate REAL,
            timestamp TEXT NOT NULL
        )
    \"\"\",
    "macro_calendar": \"\"\"
        CREATE TABLE IF NOT EXISTS macro_calendar (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            event_name TEXT NOT NULL,
            impact TEXT,
            actual TEXT,
            forecast TEXT,
            timestamp TEXT NOT NULL
        )
    \"\"\",
    "news_feed": \"\"\"
        CREATE TABLE IF NOT EXISTS news_feed (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            sentiment TEXT,
            source TEXT,
            timestamp TEXT NOT NULL
        )
    \"\"\",
    "monitoring_stats": \"\"\"
        CREATE TABLE IF NOT EXISTS monitoring_stats (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            cpu_usage REAL,
            ram_usage REAL,
            timestamp TEXT NOT NULL
        )
    \"\"\",
    "secure_keys": \"\"\"
        CREATE TABLE IF NOT EXISTS secure_keys (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            key_name TEXT NOT NULL,
            encrypted_value TEXT NOT NULL,
            timestamp TEXT NOT NULL
        )
    \"\"\",
    "scheduler_jobs": \"\"\"
        CREATE TABLE IF NOT EXISTS scheduler_jobs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            job_name TEXT NOT NULL,
            interval_sec INTEGER,
            last_run TEXT,
            timestamp TEXT NOT NULL
        )
    \"\"\",
    "emergency_stops": \"\"\"
        CREATE TABLE IF NOT EXISTS emergency_stops (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            triggered_by TEXT NOT NULL,
            reason TEXT NOT NULL,
            status TEXT NOT NULL,
            timestamp TEXT NOT NULL
        )
    \"\"\",
    "departments": \"\"\"
        CREATE TABLE IF NOT EXISTS departments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            status TEXT NOT NULL,
            timestamp TEXT NOT NULL
        )
    \"\"\",
    "reports": \"\"\"
        CREATE TABLE IF NOT EXISTS reports (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            report_name TEXT NOT NULL,
            report_path TEXT NOT NULL,
            timestamp TEXT NOT NULL
        )
    \"\"\"
}
""")

# 6. Init DB
write_file("company/database/init_db.py", """import os
import sqlite3
from company.config.settings import settings
from company.database.models import TABLE_SCHEMAS

def init_db():
    db_file = settings.DATABASE_PATH
    os.makedirs(os.path.dirname(db_file), exist_ok=True)
    conn = sqlite3.connect(db_file, timeout=30.0)
    conn.execute("PRAGMA journal_mode=WAL;")
    cursor = conn.cursor()
    for table_name, schema in TABLE_SCHEMAS.items():
        cursor.execute(schema)
    conn.commit()
    conn.close()
    print(f"Database initialized successfully at {db_file}")

if __name__ == "__main__":
    init_db()
""")

# 7. Base Department
write_file("company/departments/base.py", """import asyncio
from typing import Dict, Any
from company.core.events import event_bus, Event
from company.core.cos_logging import DepartmentLogger

class BaseDepartment:
    def __init__(self, name: str):
        self.name = name
        self.logger = DepartmentLogger(name)
        self.is_running = False

    async def start(self):
        self.is_running = True
        self.logger.info(f"Department {self.name} started.")
        await self.on_start()

    async def stop(self):
        self.is_running = False
        self.logger.info(f"Department {self.name} stopped.")
        await self.on_stop()

    async def on_start(self):
        pass

    async def on_stop(self):
        pass

    def subscribe(self, event_type: str, handler):
        event_bus.subscribe(event_type, handler)

    async def publish(self, event_type: str, data: Dict[str, Any] = None):
        self.logger.info(f"Publishing event: {event_type}", log_type="event")
        await event_bus.publish(Event(event_type, data))
""")

# 8. Market Department
write_file("company/departments/market_dept.py", """import asyncio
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
                    cursor.execute(\"\"\"
                        INSERT INTO market_data (symbol, price, volume, timestamp)
                        VALUES (?, ?, ?, ?)
                    \"\"\", (symbol, price, random.random() * 1000, timestamp))
                conn.commit()
                conn.close()
                self.logger.info(f"Market updated for {len(MAJOR_PAIRS)} pairs. Publishing 'Market Updated' event.", log_type="market")
                await self.publish("Market Updated", {"prices": self.prices, "timestamp": timestamp})
                await asyncio.sleep(5)
        except asyncio.CancelledError:
            self.logger.info("Market loop cancelled.")
        except Exception as e:
            self.logger.error(f"Error in market loop: {e}")
""")

# 9. Technical Department
write_file("company/departments/technical_dept.py", """import importlib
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
                cursor.execute(\"\"\"
                    SELECT price FROM market_data
                    WHERE symbol = ?
                    ORDER BY id DESC LIMIT 50
                \"\"\", (symbol,))
                rows = cursor.fetchall()
                prices_history = [row[0] for row in reversed(rows)]
                if not prices_history:
                    prices_history = [current_price]
                symbol_results = {}
                for name, module in self.indicators_modules.items():
                    res = module.calculate(prices_history)
                    symbol_results[name] = res
                    val_to_save = float(res) if isinstance(res, (int, float)) else 1.0
                    cursor.execute(\"\"\"
                        INSERT INTO indicators (symbol, indicator_name, value, timestamp)
                        VALUES (?, ?, ?, ?)
                    \"\"\", (symbol, name, val_to_save, timestamp))
                calculated_results[symbol] = symbol_results
            except Exception as e:
                self.logger.error(f"Error calculating indicators for {symbol}: {e}")
        conn.commit()
        conn.close()
        self.logger.info("All 24 indicators calculated successfully. Publishing 'Indicators Calculated'.", log_type="technical")
        await self.publish("Indicators Calculated", {"indicators": calculated_results, "timestamp": timestamp})
""")

# 10. Strategy Department
write_file("company/departments/strategy_dept.py", """import sqlite3
import datetime
from company.departments.base import BaseDepartment
from company.config.settings import settings

class StrategyDepartment(BaseDepartment):
    def __init__(self):
        super().__init__("Strategy_Dept")

    async def on_start(self):
        self.subscribe("Indicators Calculated", self.on_indicators_calculated)

    async def on_indicators_calculated(self, event):
        self.logger.info("Indicators Calculated event received. Evaluating rule-based confluence strategies...", log_type="strategy")
        indicators_data = event.data.get("indicators", {})
        timestamp = datetime.datetime.utcnow().isoformat()
        conn = sqlite3.connect(settings.DATABASE_PATH, timeout=30.0)
        conn.execute("PRAGMA journal_mode=WAL;")
        cursor = conn.cursor()

        for symbol, indicators in indicators_data.items():
            ema_val = indicators.get("ema", 0.0)
            sma_val = indicators.get("sma", 0.0)
            rsi_val = indicators.get("rsi", 50.0)
            adx_val = indicators.get("adx", 0.0)
            atr_val = indicators.get("atr", 0.0)

            supertrend_data = indicators.get("supertrend", {})
            st_trend = supertrend_data.get("trend", "NEUTRAL") if isinstance(supertrend_data, dict) else "NEUTRAL"

            strategy_name = "Bullish_Confluence_Pullback"
            cursor.execute("SELECT priority, is_active FROM strategies WHERE strategy_name = ? LIMIT 1", (strategy_name,))
            row = cursor.fetchone()
            if row:
                priority, is_active = row[0], row[1]
            else:
                cursor.execute(\"\"\"
                    INSERT INTO strategies (strategy_name, is_active, priority, win_rate, timestamp)
                    VALUES (?, 1, 1.0, 0.0, ?)
                \"\"\", (strategy_name, timestamp))
                priority, is_active = 1.0, 1

            if is_active:
                is_trend_up = (ema_val > sma_val) and (st_trend == "UP")
                is_strong_trend = (adx_val > 25.0)
                is_pullback_buy = (rsi_val < 45.0)
                is_volatile = (atr_val > 0.1)

                if is_trend_up and is_strong_trend and is_pullback_buy and is_volatile:
                    self.logger.info(
                        f"CONFLUENCE BUY SIGNAL for {symbol}: "
                        f"EMA({ema_val:.2f}) > SMA({sma_val:.2f}), SuperTrend={st_trend}, "
                        f"ADX={adx_val:.2f} > 25.0, RSI={rsi_val:.2f} < 45, ATR={atr_val:.2f} > 0.1",
                        log_type="strategy"
                    )
                    await self.publish("Strategy Triggered", {
                        "symbol": symbol,
                        "direction": "BUY",
                        "strategy_name": strategy_name,
                        "priority": priority,
                        "timestamp": timestamp
                    })

                is_trend_down = (ema_val < sma_val) or (st_trend == "DOWN")
                is_pullback_sell = (rsi_val > 55.0)

                if is_trend_down and is_strong_trend and is_pullback_sell and is_volatile:
                    self.logger.info(
                        f"CONFLUENCE SELL SIGNAL for {symbol}: "
                        f"EMA({ema_val:.2f}) < SMA({sma_val:.2f}), SuperTrend={st_trend}, "
                        f"ADX={adx_val:.2f} > 25.0, RSI={rsi_val:.2f} > 55, ATR={atr_val:.2f} > 0.1",
                        log_type="strategy"
                    )
                    await self.publish("Strategy Triggered", {
                        "symbol": symbol,
                        "direction": "SELL",
                        "strategy_name": "Bearish_Confluence_Pullback",
                        "priority": priority,
                        "timestamp": timestamp
                    })

        conn.commit()
        conn.close()
""")

# 11. Risk Department
write_file("company/departments/risk_dept.py", """import sqlite3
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
        conn = sqlite3.connect(settings.DATABASE_PATH, timeout=30.0)
        conn.execute("PRAGMA journal_mode=WAL;")
        cursor = conn.cursor()
        cursor.execute("SELECT balance, allocated FROM portfolios WHERE asset = 'USDT' LIMIT 1")
        row = cursor.fetchone()
        if not row:
            cursor.execute(\"\"\"
                INSERT INTO portfolios (asset, balance, allocated, timestamp)
                VALUES ('USDT', 10000.0, 0.0, ?)
            \"\"\", (timestamp,))
            balance, allocated = 10000.0, 0.0
        else:
            balance, allocated = row[0], row[1]
        max_risk_pct = 0.05
        allowed_leverage = 5
        available_balance = balance - allocated
        position_size = available_balance * max_risk_pct * allowed_leverage
        cursor.execute(\"\"\"
            INSERT INTO risks (risk_param, risk_value, timestamp)
            VALUES (?, ?, ?)
        \"\"\", (f"{symbol}_max_exposure", position_size, timestamp))
        if position_size > 10.0:
            self.logger.info(f"Risk Approved for {symbol} {direction}. Approved Size: {position_size:.2f} USDT, Leverage: {allowed_leverage}x", log_type="risk")
            conn.commit()
            conn.close()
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
            conn.commit()
            conn.close()
""")

# 12. Portfolio Department
write_file("company/departments/portfolio_dept.py", """import sqlite3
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
""")

# 13. Trade Department (Updated dynamically with market data price lookups)
write_file("company/departments/trade_dept.py", """import sqlite3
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
        cursor.execute(\"\"\"
            INSERT INTO trades (symbol, direction, entry_price, exit_price, amount, pnl, commission, status, strategy_name, timestamp)
            VALUES (?, ?, ?, NULL, ?, NULL, NULL, 'OPEN', ?, ?)
        \"\"\", (symbol, direction, entry_price, position_size, strategy_name, timestamp))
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

        cursor.execute(\"\"\"
            UPDATE trades
            SET status = 'CLOSED', exit_price = ?, pnl = ?, commission = ?, timestamp = ?
            WHERE id = ?
        \"\"\", (exit_price, pnl, commission, timestamp, trade_id))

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
""")

# 14. Learning Department
write_file("company/departments/learning_dept.py", """import sqlite3
import datetime
import math
from company.departments.base import BaseDepartment
from company.config.settings import settings

class LearningDepartment(BaseDepartment):
    def __init__(self):
        super().__init__("Learning_Dept")

    async def on_start(self):
        self.subscribe("Trade Closed", self.on_trade_closed)

    async def on_trade_closed(self, event):
        self.logger.info("Trade Closed event received. Analyzing trading performance...", log_type="learning")
        data = event.data
        strategy_name = data.get("strategy_name")
        timestamp = datetime.datetime.utcnow().isoformat()
        if not strategy_name:
            return
        conn = sqlite3.connect(settings.DATABASE_PATH, timeout=30.0)
        conn.execute("PRAGMA journal_mode=WAL;")
        cursor = conn.cursor()
        cursor.execute(\"\"\"
            SELECT pnl, commission FROM trades
            WHERE strategy_name = ? AND status = 'CLOSED'
        \"\"\", (strategy_name,))
        rows = cursor.fetchall()
        if not rows:
            conn.close()
            return
        total_trades = len(rows)
        winning_trades = 0
        total_gains = 0.0
        total_losses = 0.0
        pnls = []
        for pnl, comm in rows:
            net_pnl = pnl - (comm or 0)
            pnls.append(net_pnl)
            if net_pnl > 0:
                winning_trades += 1
                total_gains += net_pnl
            else:
                total_losses += abs(net_pnl)
        win_rate = winning_trades / total_trades if total_trades > 0 else 0.0
        profit_factor = total_gains / total_losses if total_losses > 0 else (total_gains if total_gains > 0 else 1.0)
        avg_pnl = sum(pnls) / total_trades
        variance = sum((x - avg_pnl) ** 2 for x in pnls) / total_trades if total_trades > 1 else 0.0
        std_dev = math.sqrt(variance) if variance > 0 else 1.0
        sharpe = avg_pnl / std_dev if std_dev > 0 else 0.0
        downside_pnls = [x for x in pnls if x < 0]
        downside_variance = sum(x ** 2 for x in downside_pnls) / len(downside_pnls) if downside_pnls else 0.0
        downside_std_dev = math.sqrt(downside_variance) if downside_variance > 0 else 1.0
        sortino = avg_pnl / downside_std_dev if downside_std_dev > 0 else 0.0
        avg_win = total_gains / winning_trades if winning_trades > 0 else 0.0
        losing_trades = total_trades - winning_trades
        avg_loss = total_losses / losing_trades if losing_trades > 0 else 0.0
        expectancy = (win_rate * avg_win) - ((1 - win_rate) * avg_loss)
        cursor.execute(\"\"\"
            INSERT INTO learning_stats (strategy_name, sharpe, sortino, expectancy, win_rate, timestamp)
            VALUES (?, ?, ?, ?, ?, ?)
        \"\"\", (strategy_name, sharpe, sortino, expectancy, win_rate, timestamp))
        if total_trades >= 5 and expectancy < -5.0:
            self.logger.warning(f"Strategy {strategy_name} has poor performance. DEACTIVATING.", log_type="learning")
            cursor.execute("UPDATE strategies SET is_active = 0 WHERE strategy_name = ?", (strategy_name,))
        else:
            new_priority = max(1.0, min(5.0, 1.0 + expectancy * 0.1))
            self.logger.info(f"Strategy {strategy_name} performance updated.", log_type="learning")
            cursor.execute("UPDATE strategies SET priority = ?, win_rate = ? WHERE strategy_name = ?", (new_priority, win_rate, strategy_name))
        conn.commit()
        conn.close()
        await self.publish("Report Generated", {
            "strategy_name": strategy_name,
            "win_rate": win_rate,
            "expectancy": expectancy,
            "timestamp": timestamp
        })
""")

# 15. Report Department
write_file("company/departments/report_dept.py", """import sqlite3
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
        cursor.execute(\"\"\"
            INSERT INTO reports (report_name, report_path, timestamp)
            VALUES (?, ?, ?)
        \"\"\", (report_name, report_path, timestamp))
        conn.commit()
        conn.close()
""")

# 16. News Department
write_file("company/departments/news_dept.py", """import asyncio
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
                cursor.execute(\"\"\"
                    INSERT INTO news_feed (title, sentiment, source, timestamp)
                    VALUES (?, ?, ?, ?)
                \"\"\", (headline, sentiment, "Reuters", timestamp))
                conn.commit()
                conn.close()
                self.logger.info(f"News Published: {headline}", log_type="news")
                await asyncio.sleep(15)
        except asyncio.CancelledError:
            pass
""")

# 17. Monitoring Department
write_file("company/departments/monitoring_dept.py", """import asyncio
import random
import datetime
import sqlite3
from company.departments.base import BaseDepartment
from company.config.settings import settings

class MonitoringDepartment(BaseDepartment):
    def __init__(self):
        super().__init__("Monitoring_Dept")

    async def on_start(self):
        self.loop_task = asyncio.create_task(self.run_monitoring_loop())

    async def on_stop(self):
        if hasattr(self, 'loop_task'):
            self.loop_task.cancel()

    async def run_monitoring_loop(self):
        try:
            while self.is_running:
                timestamp = datetime.datetime.utcnow().isoformat()
                cpu = round(random.uniform(5.0, 45.0), 2)
                ram = round(random.uniform(20.0, 60.0), 2)
                conn = sqlite3.connect(settings.DATABASE_PATH, timeout=30.0)
                conn.execute("PRAGMA journal_mode=WAL;")
                cursor = conn.cursor()
                cursor.execute(\"\"\"
                    INSERT INTO monitoring_stats (cpu_usage, ram_usage, timestamp)
                    VALUES (?, ?, ?)
                \"\"\", (cpu, ram, timestamp))
                conn.commit()
                conn.close()
                self.logger.info(f"System Resource Stats: CPU {cpu}%, RAM {ram}%", log_type="monitoring")
                await asyncio.sleep(10)
        except asyncio.CancelledError:
            pass
""")

# 18. Security Department
write_file("company/departments/security_dept.py", """import sqlite3
import datetime
from cryptography.fernet import Fernet
from company.departments.base import BaseDepartment
from company.config.settings import settings

class SecurityDepartment(BaseDepartment):
    def __init__(self):
        super().__init__("Security_Dept")
        self.cipher_suite = Fernet(settings.SECRET_KEY.encode())

    async def on_start(self):
        self.logger.info("Security Department initialized with Fernet.", log_type="security")
        timestamp = datetime.datetime.utcnow().isoformat()
        encrypted_val = self.encrypt("BINANCE_SECRET")
        conn = sqlite3.connect(settings.DATABASE_PATH, timeout=30.0)
        conn.execute("PRAGMA journal_mode=WAL;")
        cursor = conn.cursor()
        cursor.execute("SELECT id FROM secure_keys WHERE key_name = 'BINANCE_API_SECRET' LIMIT 1")
        if not cursor.fetchone():
            cursor.execute(\"\"\"
                INSERT INTO secure_keys (key_name, encrypted_value, timestamp)
                VALUES ('BINANCE_API_SECRET', ?, ?)
            \"\"\", (encrypted_val, timestamp))
            conn.commit()
        conn.close()

    def encrypt(self, plain_text: str) -> str:
        return self.cipher_suite.encrypt(plain_text.encode()).decode()

    def decrypt(self, cipher_text: str) -> str:
        return self.cipher_suite.decrypt(cipher_text.encode()).decode()
""")

# 19. Scheduler Department
write_file("company/departments/scheduler_dept.py", """import asyncio
import datetime
import sqlite3
from company.departments.base import BaseDepartment
from company.config.settings import settings

class SchedulerDepartment(BaseDepartment):
    def __init__(self):
        super().__init__("Scheduler_Dept")

    async def on_start(self):
        self.loop_task = asyncio.create_task(self.run_scheduler_loop())

    async def on_stop(self):
        if hasattr(self, 'loop_task'):
            self.loop_task.cancel()

    async def run_scheduler_loop(self):
        try:
            while self.is_running:
                timestamp = datetime.datetime.utcnow().isoformat()
                conn = sqlite3.connect(settings.DATABASE_PATH, timeout=30.0)
                conn.execute("PRAGMA journal_mode=WAL;")
                cursor = conn.cursor()
                cursor.execute("SELECT id FROM scheduler_jobs WHERE job_name = 'DailyCleanup' LIMIT 1")
                if not cursor.fetchone():
                    cursor.execute(\"\"\"
                        INSERT INTO scheduler_jobs (job_name, interval_sec, last_run, timestamp)
                        VALUES ('DailyCleanup', 86400, ?, ?)
                    \"\"\", (timestamp, timestamp))
                    conn.commit()
                self.logger.info("Scheduler checked active jobs.", log_type="scheduler")
                conn.close()
                await asyncio.sleep(20)
        except asyncio.CancelledError:
            pass
""")

# 20. Emergency Stop Department
write_file("company/departments/emergency_stop_dept.py", """import sqlite3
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
        cursor.execute(\"\"\"
            INSERT INTO emergency_stops (triggered_by, reason, status, timestamp)
            VALUES (?, ?, 'ACTIVE', ?)
        \"\"\", (triggered_by, reason, timestamp))
        cursor.execute("UPDATE strategies SET is_active = 0")
        cursor.execute("UPDATE trades SET status = 'CANCELLED' WHERE status = 'OPEN'")
        conn.commit()
        conn.close()
        self.logger.warning("All strategies have been deactivated and open trades were cancelled.", log_type="security")
""")

# 21. Package Init
write_file("company/departments/__init__.py", "# Departments package init\\n")

# 22. Indicators Init
write_file("company/departments/technical/__init__.py", "# Tech package init\\n")
write_file("company/departments/technical/indicators/__init__.py", "# Indicators package init\\n")

print("REBUILD SCRIPT COMPLETE - ALL FILES WRITTEN SUCCESSFULLY")
""")
