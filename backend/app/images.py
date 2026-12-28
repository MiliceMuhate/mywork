"""Imagens dos projetos, guardadas na pasta persistente com o hash do conteúdo como nome."""
import hashlib
import re

from fastapi import HTTPException, Request

from .config import UPLOADS

MAX_BYTES = 5 * 1024 * 1024
NAME = r"[0-9a-f]{32}\.(?:png|jpg|webp)"
PATH_RE = re.compile(rf"/images/({NAME})")


def _extension(data: bytes) -> str:
    # O tipo vem do conteúdo, não do nome nem do Content-Type enviados pelo cliente.
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        return "png"
    if data.startswith(b"\xff\xd8\xff"):
        return "jpg"
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return "webp"
    raise HTTPException(415, "A imagem tem de ser PNG, JPG ou WebP.")


async def save(request: Request) -> str:
    data = bytearray()
    async for chunk in request.stream():
        data += chunk
        if len(data) > MAX_BYTES:
            raise HTTPException(413, "A imagem não pode ter mais de 5 MB.")
    name = f"{hashlib.sha256(data).hexdigest()[:32]}.{_extension(bytes(data[:12]))}"
    UPLOADS.mkdir(parents=True, exist_ok=True)
    (UPLOADS / name).write_bytes(data)
    return f"/images/{name}"


def delete(path: str) -> None:
    """Apaga uma imagem enviada; ignora links externos."""
    if match := PATH_RE.fullmatch(path):
        (UPLOADS / match[1]).unlink(missing_ok=True)
