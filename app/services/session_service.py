from typing import Any

from app.core.exceptions import SessionNotFoundError
from app.models.session import SessionState, VoiceSession
from app.utils.ids import new_session_id
from app.utils.time import utc_now


class SessionService:
    def __init__(self) -> None:
        self._sessions: dict[str, VoiceSession] = {}

    def create_session(
        self, session_id: str | None = None, metadata: dict[str, Any] | None = None
    ) -> VoiceSession:
        resolved_session_id = session_id or new_session_id()
        now = utc_now()
        session = VoiceSession(
            session_id=resolved_session_id,
            created_at=now,
            updated_at=now,
            metadata=metadata or {},
        )
        self._sessions[resolved_session_id] = session
        return session

    def ensure_session(
        self, session_id: str | None = None, metadata: dict[str, Any] | None = None
    ) -> VoiceSession:
        if session_id and session_id in self._sessions:
            session = self._sessions[session_id]
            if metadata:
                session.metadata.update(metadata)
            return self.touch(session_id)
        return self.create_session(session_id=session_id, metadata=metadata)

    def get_session(self, session_id: str) -> VoiceSession:
        try:
            return self._sessions[session_id]
        except KeyError as exc:
            raise SessionNotFoundError(f"Session not found: {session_id}") from exc

    def touch(self, session_id: str) -> VoiceSession:
        session = self.get_session(session_id)
        session.updated_at = utc_now()
        if session.state == SessionState.CLOSED:
            session.state = SessionState.ACTIVE
        return session

    def increment_turn(self, session_id: str) -> VoiceSession:
        session = self.touch(session_id)
        session.turn_count += 1
        return session

    def reset_session(self, session_id: str) -> VoiceSession:
        session = self.get_session(session_id)
        session.turn_count = 0
        session.updated_at = utc_now()
        session.state = SessionState.ACTIVE
        return session

    def close_session(self, session_id: str) -> VoiceSession:
        session = self.get_session(session_id)
        session.state = SessionState.CLOSED
        session.updated_at = utc_now()
        return session
