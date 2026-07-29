"""
Agent Genome — Main FastAPI Application.
"""

from __future__ import annotations

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.api import (
    agents,
    alerts,
    audit,
    auth,
    cost,
    dashboard,
    events,
    graph,
    policies,
    search,
    settings as settings_api,
    similarity,
    ws,
)
from backend.config import get_settings
from backend.core.exceptions import register_exception_handlers
from backend.integrations.neo4j_client import close_driver, get_driver
from backend.integrations.qdrant_client import close_qdrant, get_qdrant
from backend.database import engine
from backend.services.cost_engine import load_pricing_cache

settings = get_settings()

logging.basicConfig(level=logging.INFO if not settings.debug else logging.DEBUG)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifecycle events (startup / shutdown)."""
    logger.info("Starting Agent Genome backend...")

    # Load cost pricing into memory
    async with engine.connect() as conn:
        # Avoid circular imports / detached sessions for cache load
        from sqlalchemy.ext.asyncio import AsyncSession
        async with AsyncSession(engine) as session:
            try:
                await load_pricing_cache(session)
                logger.info("Loaded pricing cache.")
            except Exception as e:
                logger.warning(f"Failed to load pricing cache (DB might not be initialized): {e}")

    # Init connections
    get_driver()
    get_qdrant()

    yield

    logger.info("Shutting down Agent Genome backend...")
    close_driver()
    close_qdrant()
    await engine.dispose()


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

# ── Middleware ───────────────────────────────────

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Exception Handlers ───────────────────────────

register_exception_handlers(app)

# ── Routers ──────────────────────────────────────

api_v1 = "/api/v1"

app.include_router(auth.router, prefix=api_v1)
app.include_router(agents.router, prefix=api_v1)
app.include_router(events.router, prefix=api_v1)
app.include_router(dashboard.router, prefix=api_v1)
app.include_router(policies.router, prefix=api_v1)
app.include_router(cost.router, prefix=api_v1)
app.include_router(graph.router, prefix=api_v1)
app.include_router(similarity.router, prefix=api_v1)
app.include_router(alerts.router, prefix=api_v1)
app.include_router(audit.router, prefix=api_v1)
app.include_router(search.router, prefix=api_v1)
app.include_router(settings_api.router, prefix=api_v1)
from backend.api import api_keys
app.include_router(api_keys.router, prefix=api_v1)

# WebSocket does not use /api/v1 prefix typically
app.include_router(ws.router)


@app.get("/healthz", tags=["health"])
async def health_check():
    """Liveness probe."""
    return {"status": "ok", "version": settings.app_version}
