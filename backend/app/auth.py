"""Sessão do único administrador: cookie HttpOnly assinado com HMAC."""
import hashlib
import hmac
import time

from fastapi import Cookie, HTTPException

from .config import ADMIN_PASSWORD, SECRET_KEY

COOKIE = "session"
SESSION_SECONDS = 7 * 24 * 3600
MAX_FAILURES = 5
WINDOW_SECONDS = 300

_failures: dict[str, list[float]] = {}


def _sign(expires: str) -> str:
    # A password entra na chave: mudá-la invalida as sessões abertas.
    key = f"{SECRET_KEY}:{ADMIN_PASSWORD}".encode()
    return hmac.new(key, expires.encode(), hashlib.sha256).hexdigest()


def create_token() -> str:
    expires = str(int(time.time()) + SESSION_SECONDS)
    return f"{expires}.{_sign(expires)}"


def is_valid(token: str | None) -> bool:
    expires, _, signature = (token or "").partition(".")
    if not hmac.compare_digest(signature.encode(), _sign(expires).encode()):
        return False
    return int(expires) > time.time()


def check_password(password: str, client: str) -> None:
    now = time.time()
    for ip in list(_failures):
        _failures[ip] = [t for t in _failures[ip] if now - t < WINDOW_SECONDS]
        if not _failures[ip]:
            del _failures[ip]
    if len(_failures.get(client, [])) >= MAX_FAILURES:
        raise HTTPException(429, "Demasiadas tentativas. Espera 5 minutos.")
    if not hmac.compare_digest(password.encode(), ADMIN_PASSWORD.encode()):
        _failures.setdefault(client, []).append(now)
        raise HTTPException(401, "Password incorreta.")
    _failures.pop(client, None)


def require_admin(session: str | None = Cookie(default=None)) -> None:
    if not is_valid(session):
        raise HTTPException(401, "Inicia sessão para continuar.")
