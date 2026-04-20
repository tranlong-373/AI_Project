import io
import math
import wave

from app.core.config import Settings
from app.models.audio import TTSRequest, TTSResult
from app.services.tts.base import BaseTTSService


class MockTTSService(BaseTTSService):
    provider_name = "mock"

    def __init__(self, settings: Settings) -> None:
        self._settings = settings

    async def synthesize(self, request: TTSRequest) -> TTSResult:
        sample_rate = self._settings.AUDIO_SAMPLE_RATE
        duration_seconds = min(max(0.55 + len(request.text) * 0.006, 0.6), 2.4)
        audio_bytes = _make_tone_wav(
            sample_rate=sample_rate,
            duration_seconds=duration_seconds,
            frequency_hz=440 + (len(request.text) % 9) * 24,
        )
        return TTSResult(
            audio_bytes=audio_bytes,
            mime_type="audio/wav",
            sample_rate=sample_rate,
            duration_seconds=duration_seconds,
            provider=self.provider_name,
            model=self._settings.TTS_MODEL_NAME,
        )


def _make_tone_wav(
    *, sample_rate: int, duration_seconds: float, frequency_hz: int
) -> bytes:
    frame_count = int(sample_rate * duration_seconds)
    amplitude = 8_000
    fade_samples = max(int(sample_rate * 0.04), 1)

    with io.BytesIO() as buffer:
        with wave.open(buffer, "wb") as wav_file:
            wav_file.setnchannels(1)
            wav_file.setsampwidth(2)
            wav_file.setframerate(sample_rate)
            for index in range(frame_count):
                fade_in = min(1.0, index / fade_samples)
                fade_out = min(1.0, (frame_count - index) / fade_samples)
                envelope = min(fade_in, fade_out)
                sample = int(
                    amplitude
                    * envelope
                    * math.sin(2 * math.pi * frequency_hz * index / sample_rate)
                )
                wav_file.writeframesraw(sample.to_bytes(2, "little", signed=True))
        return buffer.getvalue()
