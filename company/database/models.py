TABLE_SCHEMAS = {
    "system_logs": """
        CREATE TABLE IF NOT EXISTS system_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            department TEXT NOT NULL,
            log_level TEXT NOT NULL,
            message TEXT NOT NULL,
            log_type TEXT NOT NULL,
            timestamp TEXT NOT NULL
        )
    """,
    "market_data": """
        CREATE TABLE IF NOT EXISTS market_data (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            symbol TEXT NOT NULL,
            price REAL NOT NULL,
            volume REAL,
            timestamp TEXT NOT NULL
        )
    """,
    "indicators": """
        CREATE TABLE IF NOT EXISTS indicators (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            symbol TEXT NOT NULL,
            indicator_name TEXT NOT NULL,
            value REAL NOT NULL,
            timestamp TEXT NOT NULL
        )
    """,
    "strategies": """
        CREATE TABLE IF NOT EXISTS strategies (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            strategy_name TEXT NOT NULL,
            is_active INTEGER DEFAULT 1,
            priority REAL DEFAULT 1.0,
            win_rate REAL DEFAULT 0.0,
            profit_factor REAL DEFAULT 1.0,
            timestamp TEXT NOT NULL
        )
    """,
    "risks": """
        CREATE TABLE IF NOT EXISTS risks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            risk_param TEXT NOT NULL,
            risk_value REAL NOT NULL,
            timestamp TEXT NOT NULL
        )
    """,
    "trades": """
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
    """,
    "portfolios": """
        CREATE TABLE IF NOT EXISTS portfolios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            asset TEXT NOT NULL,
            balance REAL NOT NULL,
            allocated REAL NOT NULL,
            timestamp TEXT NOT NULL
        )
    """,
    "learning_stats": """
        CREATE TABLE IF NOT EXISTS learning_stats (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            strategy_name TEXT NOT NULL,
            sharpe REAL,
            sortino REAL,
            expectancy REAL,
            win_rate REAL,
            timestamp TEXT NOT NULL
        )
    """,
    "macro_calendar": """
        CREATE TABLE IF NOT EXISTS macro_calendar (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            event_name TEXT NOT NULL,
            impact TEXT,
            actual TEXT,
            forecast TEXT,
            timestamp TEXT NOT NULL
        )
    """,
    "news_feed": """
        CREATE TABLE IF NOT EXISTS news_feed (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            sentiment TEXT,
            source TEXT,
            timestamp TEXT NOT NULL
        )
    """,
    "monitoring_stats": """
        CREATE TABLE IF NOT EXISTS monitoring_stats (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            cpu_usage REAL,
            ram_usage REAL,
            timestamp TEXT NOT NULL
        )
    """,
    "secure_keys": """
        CREATE TABLE IF NOT EXISTS secure_keys (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            key_name TEXT NOT NULL,
            encrypted_value TEXT NOT NULL,
            timestamp TEXT NOT NULL
        )
    """,
    "scheduler_jobs": """
        CREATE TABLE IF NOT EXISTS scheduler_jobs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            job_name TEXT NOT NULL,
            interval_sec INTEGER,
            last_run TEXT,
            timestamp TEXT NOT NULL
        )
    """,
    "emergency_stops": """
        CREATE TABLE IF NOT EXISTS emergency_stops (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            triggered_by TEXT NOT NULL,
            reason TEXT NOT NULL,
            status TEXT NOT NULL,
            timestamp TEXT NOT NULL
        )
    """,
    "departments": """
        CREATE TABLE IF NOT EXISTS departments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            status TEXT NOT NULL,
            timestamp TEXT NOT NULL
        )
    """,
    "reports": """
        CREATE TABLE IF NOT EXISTS reports (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            report_name TEXT NOT NULL,
            report_path TEXT NOT NULL,
            timestamp TEXT NOT NULL
        )
    """
}
