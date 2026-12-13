from __future__ import annotations

from fastapi.testclient import TestClient


def test_health_check_and_security_headers(client: TestClient) -> None:
    response = client.get("/health", headers={"X-Request-ID": "req-health-123"})
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["zero_retention_mode"] is True
    assert body["rate_limiter_backend"] == "in_memory"

    assert response.headers["X-Request-ID"] == "req-health-123"
    assert response.headers["X-Content-Type-Options"] == "nosniff"
    assert response.headers["X-Frame-Options"] == "DENY"
    assert "Content-Security-Policy" in response.headers
