from __future__ import annotations

import re
from dataclasses import dataclass
from typing import FrozenSet

from fastapi import UploadFile

from app.core.exceptions import PayloadTooLargeError, UnsupportedMediaError, ValidationError

ALLOWED_MIME_TYPES: FrozenSet[str] = frozenset(
    {
        "image/jpeg",
        "image/png",
        "image/webp",
        "application/pdf",
    }
)

_FILENAME_SAFE_RE = re.compile(r"[^A-Za-z0-9._-]+")


@dataclass(frozen=True)
class InMemoryDocument:
    """Ephemeral in-memory representation of a validated uploaded file."""

    safe_filename: str
    detected_mime: str
    content: bytes


def sanitize_filename(raw_name: str | None) -> str:
    """Strip path components and unsafe characters from an uploaded filename."""
    base = (raw_name or "document").replace("\\", "/").split("/")[-1].strip()
    cleaned = _FILENAME_SAFE_RE.sub("_", base).strip("._")
    return cleaned[:100] or "document"


def detect_mime_from_magic_bytes(data: bytes) -> str:
    """Identify image or PDF type strictly from file header magic bytes."""
    if len(data) < 4:
        raise UnsupportedMediaError("Uploaded file is empty or too small to be valid.")

    if data.startswith(b"\xff\xd8\xff"):
        return "image/jpeg"
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        return "image/png"
    if len(data) >= 12 and data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return "image/webp"
    if data.startswith(b"%PDF-"):
        return "application/pdf"

    raise UnsupportedMediaError(
        "Unsupported file format. Only JPEG, PNG, WebP images and PDF documents are allowed."
    )


async def read_validated_upload(
    upload: UploadFile,
    *,
    max_bytes: int,
    allow_pdf: bool = True,
) -> InMemoryDocument:
    """Read an uploaded file into memory while enforcing size and magic-byte constraints."""
    chunks: list[bytes] = []
    total = 0
    chunk_size = 256 * 1024

    while True:
        chunk = await upload.read(chunk_size)
        if not chunk:
            break
        total += len(chunk)
        if total > max_bytes:
            raise PayloadTooLargeError(
                f"File exceeds maximum allowed size of {max_bytes // (1024 * 1024)} MB."
            )
        chunks.append(chunk)

    if total == 0:
        raise ValidationError("Uploaded file is empty.")

    content = b"".join(chunks)
    detected_mime = detect_mime_from_magic_bytes(content)
    if not allow_pdf and detected_mime == "application/pdf":
        raise UnsupportedMediaError("This endpoint only accepts image files (JPEG, PNG, WebP).")

    return InMemoryDocument(
        safe_filename=sanitize_filename(upload.filename),
        detected_mime=detected_mime,
        content=content,
    )
