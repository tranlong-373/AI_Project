from typing import Any, Literal

from pydantic import BaseModel, Field


IncomingWebSocketType = Literal[
    "session.start",
    "session.reset",
    "audio.chunk",
    "audio.end",
    "text.message",
    "ping",
]


class VoiceWebSocketMessage(BaseModel):
    type: IncomingWebSocketType
    session_id: str | None = None
    text: str | None = None
    audio: str | None = None
    mime_type: str = "audio/webm"
    metadata: dict[str, Any] = Field(default_factory=dict)
