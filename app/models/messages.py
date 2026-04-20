from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, Field

from app.utils.time import utc_now


ChatRole = Literal["system", "user", "assistant", "tool"]


class ChatMessage(BaseModel):
    role: ChatRole
    content: str
    timestamp: datetime = Field(default_factory=utc_now)
    metadata: dict[str, Any] = Field(default_factory=dict)

    @classmethod
    def system(cls, content: str) -> "ChatMessage":
        return cls(role="system", content=content)

    @classmethod
    def user(cls, content: str, metadata: dict[str, Any] | None = None) -> "ChatMessage":
        return cls(role="user", content=content, metadata=metadata or {})

    @classmethod
    def assistant(
        cls, content: str, metadata: dict[str, Any] | None = None
    ) -> "ChatMessage":
        return cls(role="assistant", content=content, metadata=metadata or {})
