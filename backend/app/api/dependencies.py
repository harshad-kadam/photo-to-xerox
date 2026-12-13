from __future__ import annotations

from fastapi import Depends, Request

from app.core.config import Settings, get_settings
from app.core.rate_limit import SlidingWindowRateLimiter
from app.services.image_processor import XeroxImageProcessor
from app.services.pdf_service import PdfService
from app.services.xerox_service import XeroxService


def get_rate_limiter(request: Request) -> SlidingWindowRateLimiter:
    """Retrieve the application-scoped rate limiter."""
    return request.app.state.rate_limiter


async def enforce_rate_limit(
    request: Request,
    settings: Settings = Depends(get_settings),
    limiter: SlidingWindowRateLimiter = Depends(get_rate_limiter),
) -> None:
    """Enforce per-client sliding-window rate limit on public API endpoints."""
    client_ip = "unknown"
    if settings.trusted_proxy_headers:
        forwarded_for = request.headers.get("X-Forwarded-For", "").split(",")[0].strip()
        if forwarded_for:
            client_ip = forwarded_for
    if client_ip == "unknown" and request.client is not None:
        client_ip = request.client.host
    await limiter.check(client_ip)


def get_xerox_service(settings: Settings = Depends(get_settings)) -> XeroxService:
    """Construct XeroxService with stateless processors."""
    return XeroxService(
        image_processor=XeroxImageProcessor(),
        pdf_service=PdfService(),
        settings=settings,
    )
