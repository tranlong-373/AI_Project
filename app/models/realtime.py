from pydantic import BaseModel, Field


class VoiceTurnResult(BaseModel):
    session_id: str
    transcript: str
    assistant_text: str
    audio_bytes: bytes = Field(repr=False)
    audio_mime_type: str
    audio_sample_rate: int
    stt_provider: str | None = None
    llm_provider: str
    tts_provider: str
