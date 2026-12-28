import os
from pathlib import Path

from dotenv import load_dotenv

# O .env só existe em desenvolvimento. Em produção, o ShipFast define as variáveis.
ROOT = Path(__file__).resolve().parents[2]
load_dotenv(ROOT / ".env")


def _required(name: str, min_length: int) -> str:
    value = os.getenv(name, "")
    if len(value) < min_length:
        raise RuntimeError(f"Define a variável {name} com pelo menos {min_length} caracteres.")
    return value


def _database_url() -> str:
    if url := os.getenv("DATABASE_URL"):
        return url
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    return f"sqlite:///{(DATA_DIR / 'app.db').as_posix()}"


DATA_DIR = Path(os.getenv("DATA_DIR") or ROOT / "data")
UPLOADS = DATA_DIR / "uploads"
ADMIN_PASSWORD = _required("ADMIN_PASSWORD", 12)
SECRET_KEY = _required("SECRET_KEY", 32)
DATABASE_URL = _database_url()
# Só um APP_URL explicitamente http:// (desenvolvimento ou acesso por IP) dispensa HTTPS no cookie.
COOKIE_SECURE = not os.getenv("APP_URL", "").startswith("http://")
