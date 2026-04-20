import pytest

from app.core.config import Settings
from app.memory import InMemoryLongTermMemoryStore, MemoryService
from app.persona import PersonaService
from app.realtime import AudioStreamService, RealtimeOrchestrator
from app.services.llm import MockLLMService
from app.services.session_service import SessionService
from app.services.stt import MockSTTService
from app.services.tts import MockTTSService


@pytest.mark.asyncio
async def test_orchestrator_text_turn(settings: Settings) -> None:
    orchestrator = _make_orchestrator(settings)

    result = await orchestrator.handle_text_turn(text="Xin chào")

    assert result.session_id
    assert result.transcript == "Xin chào"
    assert result.assistant_text
    assert result.audio_bytes.startswith(b"RIFF")


@pytest.mark.asyncio
async def test_orchestrator_audio_turn(settings: Settings) -> None:
    orchestrator = _make_orchestrator(settings)
    session_id = orchestrator.start_session("s1")

    await orchestrator.accept_audio_chunk(
        session_id=session_id,
        chunk=b"0" * 512,
        metadata={"mock_transcript": "Audio test"},
    )
    result = await orchestrator.finish_audio_turn(
        session_id=session_id,
        mime_type="audio/webm",
    )

    assert result.transcript == "Audio test"
    assert result.stt_provider == "mock"


def _make_orchestrator(settings: Settings) -> RealtimeOrchestrator:
    return RealtimeOrchestrator(
        settings=settings,
        session_service=SessionService(),
        memory_service=MemoryService(max_turns=settings.MEMORY_MAX_TURNS),
        long_term_memory=InMemoryLongTermMemoryStore(),
        persona_service=PersonaService(settings),
        audio_stream_service=AudioStreamService(
            max_buffer_bytes=settings.WS_MAX_MESSAGE_SIZE,
            min_audio_bytes=settings.AUDIO_MIN_BYTES_TO_TRANSCRIBE,
        ),
        stt_service=MockSTTService(settings),
        llm_service=MockLLMService(settings),
        tts_service=MockTTSService(settings),
    )
