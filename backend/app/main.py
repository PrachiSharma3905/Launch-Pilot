"""FastAPI application factory and middleware configuration."""

from contextlib import asynccontextmanager
from collections.abc import AsyncGenerator
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.auth import router as auth_router
from app.api.health import router as health_router
from app.api.projects import router as projects_router
from app.config import get_settings
from app.db.session import init_db


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Initialize database tables on application startup."""
    init_db()
    yield


def create_app() -> FastAPI:
    settings = get_settings()
    application = FastAPI(
        title="LaunchPilot AI",
        version="0.1.0",
        lifespan=lifespan,
        telemetry={"logs": False},
    )

    # Initialize tables directly as well for test clients
    init_db()

    application.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Health check router (public)
    application.include_router(health_router)

    # Authentication routers (mounted at /auth and /api/auth)
    application.include_router(auth_router)
    application.include_router(auth_router, prefix="/api")

    # Projects CRUD routers (mounted at root /projects and prefixed /api/projects)
    application.include_router(projects_router)
    application.include_router(projects_router, prefix="/api")

    return application


app = create_app()
