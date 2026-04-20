from app.core.config import Settings
from app.models.audio import STTRequest, STTResult
from app.services.stt.base import BaseSTTService


class MockSTTService(BaseSTTService):
    provider_name = "mock"

    def __init__(self, settings: Settings) -> None:
        self._settings = settings

    async def transcribe(self, request: STTRequest) -> STTResult:
        transcript = request.metadata.get("mock_transcript")
        if not transcript:
            transcript = (
                f"{self._settings.MOCK_STT_TRANSCRIPT} "
                f"(audio={len(request.audio_bytes)} bytes)"
            )
        return STTResult(
            text=str(transcript).strip(),
            language=request.language,
            confidence=0.5,
            provider=self.provider_name,
            model=self._settings.STT_MODEL_NAME,
        )
