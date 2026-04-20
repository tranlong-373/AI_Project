from typing import Any

from pydantic import BaseModel, Field


class AudioSegment(BaseModel):
    session_id: str
    audio_bytes: bytes = Field(repr=False)
    mime_type: str = "application/octet-stream"
    language: str = "vi"
    metadata: dict[str, Any] = Field(default_factory=dict)

    @property
    def size_bytes(self) -> int:
        return len(self.audio_bytes)


class STTRequest(BaseModel):
    session_id: str
    audio_bytes: bytes = Field(repr=False)
    mime_type: str = "application/octet-stream"
    language: str = "vi"
    metadata: dict[str, Any] = Field(default_factory=dict)


class STTResult(BaseModel):
    text: str
    language: str = "vi"
    confidence: float | None = None
    duration_seconds: float | None = None
    is_final: bool = True
    provider: str
    model: str


class TTSRequest(BaseModel):
    session_id: str
    text: str
    voice: str | None = None
    language: str = "vi"
    metadata: dict[str, Any] = Field(default_factory=dict)


class TTSResult(BaseModel):
    audio_bytes: bytes = Field(repr=False)
    mime_type: str
    sample_rate: int
    duration_seconds: float
    provider: str
    model: str
