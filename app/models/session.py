from datetime import datetime
from enum import Enum
from typing import Any

from pydantic import BaseModel, Field

from app.utils.time import utc_now


class SessionState(str, Enum):
    ACTIVE = "active"
    CLOSED = "closed"


class VoiceSession(BaseModel):
    session_id: str
    created_at: datetime = Field(default_factory=utc_now)
    updated_at: datetime = Field(default_factory=utc_now)
    metadata: dict[str, Any] = Field(default_factory=dict)
    turn_count: int = 0
    state: SessionState = SessionState.ACTIVE
