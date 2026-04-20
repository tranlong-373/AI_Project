from fastapi import APIRouter, Depends

from app.core.dependencies import ServiceContainer, get_container
from app.schemas.chat import TextChatRequest, TextChatResponse
from app.utils.audio import encode_audio_base64

router = APIRouter(tags=["chat"])


@router.post("/chat/text", response_model=TextChatResponse)
async def chat_text(
    request: TextChatRequest,
    container: ServiceContainer = Depends(get_container),
) -> TextChatResponse:
    result = await container.orchestrator.handle_text_turn(
        text=request.text,
        session_id=request.session_id,
        metadata=request.metadata,
    )
    return TextChatResponse(
        session_id=result.session_id,
        user_text=result.transcript,
        assistant_text=result.assistant_text,
        audio_base64=encode_audio_base64(result.audio_bytes),
        audio_mime_type=result.audio_mime_type,
        audio_sample_rate=result.audio_sample_rate,
    )
