import sqlite3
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
            cursor.execute("""
                INSERT INTO secure_keys (key_name, encrypted_value, timestamp)
                VALUES ('BINANCE_API_SECRET', ?, ?)
            """, (encrypted_val, timestamp))
            conn.commit()
        conn.close()

    def encrypt(self, plain_text: str) -> str:
        return self.cipher_suite.encrypt(plain_text.encode()).decode()

    def decrypt(self, cipher_text: str) -> str:
        return self.cipher_suite.decrypt(cipher_text.encode()).decode()
