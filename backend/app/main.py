"""FastAPI application factory with lifespan (migration + seed on startup)."""
from __future__ import annotations

import logging
import subprocess
from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.database import SessionLocal
from seed import seed_data

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Run Alembic migrations and seed data on startup."""
    logger.info("Running database migrations...")
    subprocess.run(["alembic", "upgrade", "head"], check=True)  # noqa: S603, S607

    logger.info("Seeding database...")
    db = SessionLocal()
    try:
        seed_data.seed_database(db)
    finally:
        db.close()

    logger.info("Startup complete.")
    yield


def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""
    app = FastAPI(
        title="Taskify API",
        description="Team Kanban board API — phase 1",
        version="1.0.0",
        lifespan=lifespan,
    )

    # Register routers
    from app.api.routes import health, users, projects, tasks, comments  # noqa: PLC0415

    app.include_router(health.router)
    app.include_router(users.router)
    app.include_router(projects.router)
    app.include_router(tasks.router)
    app.include_router(comments.router)

    @app.exception_handler(Exception)
    async def generic_exception_handler(request: Request, exc: Exception) -> JSONResponse:
        """Suppress stack traces; return generic 500 to client."""
        logger.exception("Unhandled exception on %s %s", request.method, request.url)
        return JSONResponse(status_code=500, content={"detail": "Internal server error"})

    return app


app = create_app()
