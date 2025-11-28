"""FastAPI application entry point."""

from contextlib import asynccontextmanager

from fastapi import FastAPI

from middling.db import init_db
from middling.routes import agents, health, webhooks


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan handler."""
    # Startup: create database tables
    init_db()
    yield
    # Shutdown: cleanup if needed


app = FastAPI(
    title="Middling Company API",
    description="AI-native company operations - agent orchestration and coordination",
    version="0.1.0",
    lifespan=lifespan,
)

# Register routes
app.include_router(health.router, tags=["health"])
app.include_router(agents.router, prefix="/agents", tags=["agents"])
app.include_router(webhooks.router, prefix="/webhooks", tags=["webhooks"])


def cli() -> None:
    """CLI entry point for running the server."""
    import uvicorn

    uvicorn.run(
        "middling.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
    )


if __name__ == "__main__":
    cli()
