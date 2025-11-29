"""Metrics models for tracking agent runs."""

from datetime import datetime

from sqlmodel import Field, SQLModel


class AgentRun(SQLModel, table=True):
    """Tracks individual agent scenario runs."""

    __tablename__ = "agent_runs"

    id: int | None = Field(default=None, primary_key=True)
    scenario: str = Field(index=True)
    status: str = Field(index=True)  # "started", "completed", "failed"
    duration_seconds: float | None = None
    token_count: int | None = None
    error_message: str | None = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
