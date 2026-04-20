import pytest

from app.core.config import Settings
from app.models.audio import STTRequest, TTSRequest
from app.models.llm import LLMRequest
from app.models.messages import ChatMessage
from app.services.llm import MockLLMService
from app.services.stt import MockSTTService
from app.services.tts import MockTTSService


@pytest.mark.asyncio
async def test_mock_stt_uses_metadata_transcript(settings: Settings) -> None:
    service = MockSTTService(settings)

    result = await service.transcribe(
        STTRequest(
            session_id="s1",
            audio_bytes=b"audio",
            metadata={"mock_transcript": "Xin chào Miu"},
        )
    )

    assert result.text == "Xin chào Miu"
    assert result.provider == "mock"


@pytest.mark.asyncio
async def test_mock_llm_generates_response(settings: Settings) -> None:
    service = MockLLMService(settings)

    result = await service.generate(
        LLMRequest(
            session_id="s1",
            messages=[
                ChatMessage.system("persona"),
                ChatMessage.user("Bạn khỏe không?"),
            ],
        )
    )

    assert "Bạn vừa nói" in result.text
    assert result.provider == "mock"


@pytest.mark.asyncio
async def test_mock_tts_returns_wav(settings: Settings) -> None:
    service = MockTTSService(settings)

    result = await service.synthesize(TTSRequest(session_id="s1", text="Xin chào"))

    assert result.mime_type == "audio/wav"
    assert result.audio_bytes.startswith(b"RIFF")
    assert result.sample_rate == settings.AUDIO_SAMPLE_RATE
