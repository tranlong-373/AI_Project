from fastapi import APIRouter, Depends

from app.core.dependencies import ServiceContainer, get_container
from app.schemas.session import (
    CreateSessionRequest,
    ResetSessionRequest,
    SessionResponse,
)

router = APIRouter(tags=["sessions"])


@router.post("/session/create", response_model=SessionResponse)
async def create_session(
    request: CreateSessionRequest,
    container: ServiceContainer = Depends(get_container),
) -> SessionResponse:
    session = container.session_service.create_session(
        session_id=request.session_id,
        metadata=request.metadata,
    )
    return SessionResponse.from_session(session)


@router.post("/session/reset", response_model=SessionResponse)
async def reset_session(
    request: ResetSessionRequest,
    container: ServiceContainer = Depends(get_container),
) -> SessionResponse:
    container.orchestrator.reset_session(request.session_id)
    session = container.session_service.get_session(request.session_id)
    return SessionResponse.from_session(session)
