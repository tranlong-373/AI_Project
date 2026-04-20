from typing import Any

from pydantic import BaseModel, Field

from app.models.session import VoiceSession


class CreateSessionRequest(BaseModel):
    session_id: str | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)


class ResetSessionRequest(BaseModel):
    session_id: str


class SessionResponse(BaseModel):
    session_id: str
    created_at: str
    updated_at: str
    turn_count: int
    state: str
    metadata: dict[str, Any]

    @classmethod
    def from_session(cls, session: VoiceSession) -> "SessionResponse":
        return cls(
            session_id=session.session_id,
            created_at=session.created_at.isoformat(),
            updated_at=session.updated_at.isoformat(),
            turn_count=session.turn_count,
            state=session.state.value,
            metadata=session.metadata,
        )
