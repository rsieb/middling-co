"""Conversation log model for persisting agent conversations."""

import json
from datetime import datetime

from sqlmodel import Field, SQLModel


class ConversationLog(SQLModel, table=True):
    """Stores complete agent conversation logs."""

    __tablename__ = "conversation_logs"

    id: int | None = Field(default=None, primary_key=True)
    scenario_name: str = Field(index=True)
    scenario_text: str
    messages: str  # JSON string of message list
    agent_count: int
    turn_count: int
    created_at: datetime = Field(default_factory=datetime.utcnow)

    def get_messages(self) -> list[dict]:
        """Deserialize messages from JSON."""
        return json.loads(self.messages)

    def set_messages(self, messages: list[dict]) -> None:
        """Serialize messages to JSON."""
        self.messages = json.dumps(messages)
