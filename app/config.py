import os
from pathlib import Path

from dotenv import load_dotenv


PROJECT_DIR = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_DIR / ".env")

SECRET_KEY = os.getenv("SECRET_KEY", "")
DATABASE_PATH = os.getenv("DATABASE_PATH", str(PROJECT_DIR / "data" / "tugas.db"))
TOKEN_EXPIRE_MINUTES = 60


def check_config():
    # Aplikasi berhenti jika pengguna belum mengatur kunci rahasianya.
    if len(SECRET_KEY.strip()) < 32:
        raise RuntimeError("Isi SECRET_KEY di .env dengan kunci acak minimal 32 karakter.")
