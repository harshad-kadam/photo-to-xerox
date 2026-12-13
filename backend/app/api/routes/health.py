from __future__ import annotations

from fastapi import APIRouter, Depends, Request

from app.core.config import Settings, get_settings
from app.domain.schemas import HealthResponse

router = APIRouter(tags=["Health"])


@router.get("/health", response_model=HealthResponse, summary="Service health check")
async def health_check(
    request: Request,
    settings: Settings = Depends(get_settings),
) -> HealthResponse:
    """Return service liveness and rate-limiter backend status."""
    limiter = getattr(request.app.state, "rate_limiter", None)
    backend_status = await limiter.health_status() if limiter is not None else "in_memory"
    return HealthResponse(
        status="ok",
        app_name=settings.app_name,
        environment=settings.app_env,
        rate_limiter_backend=backend_status,
        zero_retention_mode=True,
    )
