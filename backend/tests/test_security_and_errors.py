from __future__ import annotations

from fastapi.testclient import TestClient

from app.core.config import Settings
from app.main import create_app
from tests.conftest import make_sample_png_bytes


def test_rejects_spoofed_file_magic_bytes(client: TestClient) -> None:
    fake_png = b"#!/bin/sh\nrm -rf /\n"
    response = client.post(
        "/api/v1/xerox/preview",
        files={"file": ("shell.png", fake_png, "image/png")},
    )
    assert response.status_code == 415
    body = response.json()
    assert body["error"]["code"] == "UNSUPPORTED_MEDIA_TYPE"
    assert "Traceback" not in response.text


def test_rejects_invalid_json_options(client: TestClient) -> None:
    response = client.post(
        "/api/v1/xerox/preview",
        files={"file": ("ok.png", make_sample_png_bytes(), "image/png")},
        data={"options": "{not-valid-json"},
    )
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"


def test_rejects_empty_upload(client: TestClient) -> None:
    response = client.post(
        "/api/v1/xerox/preview",
        files={"file": ("empty.png", b"", "image/png")},
    )
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"


def test_rate_limiting_enforced() -> None:
    strict_settings = Settings(
        app_env="test",
        allowed_hosts="localhost,127.0.0.1,testserver",
        rate_limit_enabled=True,
        rate_limit_requests=2,
        rate_limit_window_seconds=60,
        redis_url="",
    )
    app = create_app(strict_settings)
    png_bytes = make_sample_png_bytes()

    with TestClient(app) as client:
        for _ in range(2):
            res = client.post(
                "/api/v1/xerox/preview",
                files={"file": ("ok.png", png_bytes, "image/png")},
            )
            assert res.status_code == 200

        blocked = client.post(
            "/api/v1/xerox/preview",
            files={"file": ("ok.png", png_bytes, "image/png")},
        )
        assert blocked.status_code == 429
        assert blocked.json()["error"]["code"] == "RATE_LIMIT_EXCEEDED"
        assert "Retry-After" in blocked.headers
