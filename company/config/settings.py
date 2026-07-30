import os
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
