from typing import Any

from pydantic import BaseModel, Field

from app.models.messages import ChatMessage


class LLMRequest(BaseModel):
    session_id: str
    messages: list[ChatMessage]
    temperature: float = 0.7
    max_tokens: int | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)

    def to_openai_messages(self) -> list[dict[str, str]]:
        return [
            {"role": message.role, "content": message.content}
            for message in self.messages
            if message.role in {"system", "user", "assistant"}
        ]


class LLMResult(BaseModel):
    text: str
    provider: str
    model: str
    usage: dict[str, Any] = Field(default_factory=dict)
