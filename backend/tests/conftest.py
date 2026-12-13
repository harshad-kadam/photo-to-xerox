from __future__ import annotations

import io
from typing import Generator

import pytest
from fastapi.testclient import TestClient
from PIL import Image, ImageDraw
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

from app.core.config import Settings
from app.main import create_app


@pytest.fixture()
def test_settings() -> Settings:
    return Settings(
        app_env="test",
        debug=False,
        log_level="WARNING",
        allowed_hosts="localhost,127.0.0.1,testserver",
        rate_limit_enabled=True,
        rate_limit_requests=50,
        rate_limit_window_seconds=60,
        redis_url="",
    )


@pytest.fixture()
def client(test_settings: Settings) -> Generator[TestClient, None, None]:
    app = create_app(test_settings)
    with TestClient(app) as test_client:
        yield test_client


def make_sample_png_bytes(width: int = 400, height: int = 300) -> bytes:
    """Create an in-memory PNG image with dark text lines on a shaded background."""
    img = Image.new("RGB", (width, height), color=(210, 205, 195))
    draw = ImageDraw.Draw(img)
    draw.rectangle([30, 30, width - 30, height - 30], outline=(30, 30, 30), width=3)
    draw.text((50, 60), "XeroxPrep AI Test Document", fill=(20, 20, 20))
    draw.line([(50, 100), (width - 50, 100)], fill=(15, 15, 15), width=4)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def make_sample_jpeg_bytes(width: int = 400, height: int = 300) -> bytes:
    """Create an in-memory JPEG image."""
    img = Image.new("RGB", (width, height), color=(225, 220, 210))
    draw = ImageDraw.Draw(img)
    draw.text((40, 50), "Sample Mobile Photo", fill=(10, 10, 10))
    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=90)
    return buf.getvalue()


def make_sample_pdf_bytes(num_pages: int = 2) -> bytes:
    """Create an in-memory multi-page PDF."""
    buf = io.BytesIO()
    c = canvas.Canvas(buf, pagesize=A4)
    for page_num in range(1, num_pages + 1):
        c.drawString(72, 750, f"Test PDF Page {page_num}")
        c.showPage()
    c.save()
    return buf.getvalue()
