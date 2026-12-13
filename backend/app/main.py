from __future__ import annotations

from contextlib import asynccontextmanager
from pathlib import Path
from typing import AsyncIterator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.api.routes.health import router as health_router
from app.api.routes.xerox import router as xerox_router
from app.core.config import Settings, get_settings
from app.core.exceptions import register_exception_handlers
from app.core.logging import configure_logging, get_logger
from app.core.middleware import RequestContextAndSecurityMiddleware
from app.core.rate_limit import SlidingWindowRateLimiter

logger = get_logger(__name__)

FRONTEND_DIST_DIR = Path(__file__).resolve().parents[3] / "frontend" / "dist"


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Initialize and clean up application-scoped resources."""
    settings: Settings = app.state.settings
    limiter = SlidingWindowRateLimiter(
        enabled=settings.rate_limit_enabled,
        max_requests=settings.rate_limit_requests,
        window_seconds=settings.rate_limit_window_seconds,
        redis_url=settings.redis_url,
    )
    await limiter.initialize()
    app.state.rate_limiter = limiter
    logger.info(
        "Application started",
        extra={"extra_data": {"env": settings.app_env, "zero_retention": True}},
    )
    try:
        yield
    finally:
        await limiter.close()
        logger.info("Application shutdown complete")


def create_app(settings: Settings | None = None) -> FastAPI:
    """Create and configure the FastAPI application."""
    cfg = settings or get_settings()
    configure_logging(cfg.log_level)

    app = FastAPI(
        title=cfg.app_name,
        version="1.0.0",
        docs_url="/api/docs" if cfg.debug else None,
        redoc_url="/api/redoc" if cfg.debug else None,
        openapi_url="/api/openapi.json" if cfg.debug else None,
        lifespan=lifespan,
    )
    app.state.settings = cfg

    app.add_middleware(RequestContextAndSecurityMiddleware)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=cfg.cors_origin_list,
        allow_credentials=False,
        allow_methods=["GET", "POST", "OPTIONS"],
        allow_headers=["Content-Type", "X-Request-ID"],
        expose_headers=["X-Request-ID", "X-Ink-Saved-Percent", "X-Page-Count", "Content-Disposition"],
    )
    if cfg.allowed_host_list and "*" not in cfg.allowed_host_list:
        app.add_middleware(TrustedHostMiddleware, allowed_hosts=cfg.allowed_host_list)

    register_exception_handlers(app)

    app.include_router(health_router)
    app.include_router(xerox_router)

    if FRONTEND_DIST_DIR.is_dir():
        assets_dir = FRONTEND_DIST_DIR / "assets"
        if assets_dir.is_dir():
            app.mount("/assets", StaticFiles(directory=str(assets_dir)), name="assets")

        @app.get("/", include_in_schema=False)
        async def serve_spa_index() -> FileResponse:
            return FileResponse(str(FRONTEND_DIST_DIR / "index.html"))

        @app.get("/{full_path:path}", include_in_schema=False)
        async def serve_spa_fallback(full_path: str) -> FileResponse:
            candidate = FRONTEND_DIST_DIR / full_path
            if candidate.is_file() and FRONTEND_DIST_DIR in candidate.resolve().parents:
                return FileResponse(str(candidate))
            return FileResponse(str(FRONTEND_DIST_DIR / "index.html"))

    return app


app = create_app()
