import pytest

from app.core.exceptions import SessionNotFoundError
from app.models.session import SessionState
from app.services.session_service import SessionService


def test_session_create_and_reset() -> None:
    service = SessionService()
    session = service.create_session(metadata={"source": "test"})

    service.increment_turn(session.session_id)
    reset = service.reset_session(session.session_id)

    assert reset.turn_count == 0
    assert reset.metadata["source"] == "test"
    assert reset.state == SessionState.ACTIVE


def test_session_close_and_touch_reactivates() -> None:
    service = SessionService()
    session = service.create_session("fixed")

    service.close_session(session.session_id)
    touched = service.touch(session.session_id)

    assert touched.state == SessionState.ACTIVE


def test_missing_session_raises() -> None:
    service = SessionService()

    with pytest.raises(SessionNotFoundError):
        service.get_session("missing")
