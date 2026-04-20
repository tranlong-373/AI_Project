from typing import Any

from pydantic import BaseModel, Field


class TextChatRequest(BaseModel):
    text: str = Field(min_length=1, max_length=8_000)
    session_id: str | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)


class TextChatResponse(BaseModel):
    session_id: str
    user_text: str
    assistant_text: str
    audio_base64: str
    audio_mime_type: str
    audio_sample_rate: int
