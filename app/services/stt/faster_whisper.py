import tempfile
from pathlib import Path
from typing import Any

from app.core.config import Settings
from app.core.exceptions import ProviderConfigurationError
from app.models.audio import STTRequest, STTResult
from app.services.stt.base import BaseSTTService


class FasterWhisperSTTService(BaseSTTService):
    provider_name = "faster_whisper"

    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._model: Any | None = None

    def _load_model(self) -> Any:
        if self._model is not None:
            return self._model
        try:
            from faster_whisper import WhisperModel
        except ImportError as exc:
            raise ProviderConfigurationError(
                "faster-whisper is not installed. Add it to requirements and install "
                "model assets before using STT_PROVIDER=faster_whisper."
            ) from exc

        self._model = WhisperModel(self._settings.STT_MODEL_NAME)
        return self._model

    async def transcribe(self, request: STTRequest) -> STTResult:
        model = self._load_model()
        suffix = _suffix_from_mime_type(request.mime_type)
        with tempfile.NamedTemporaryFile(suffix=suffix, delete=True) as audio_file:
            audio_file.write(request.audio_bytes)
            audio_file.flush()
            segments, info = model.transcribe(
                audio_file.name,
                language=request.language,
                vad_filter=True,
            )
            text = " ".join(segment.text.strip() for segment in segments).strip()

        return STTResult(
            text=text,
            language=getattr(info, "language", request.language),
            confidence=None,
            duration_seconds=getattr(info, "duration", None),
            provider=self.provider_name,
            model=self._settings.STT_MODEL_NAME,
        )


def _suffix_from_mime_type(mime_type: str) -> str:
    if "webm" in mime_type:
        return ".webm"
    if "wav" in mime_type:
        return ".wav"
    if "mpeg" in mime_type or "mp3" in mime_type:
        return ".mp3"
    return Path("audio.bin").suffix or ".bin"
