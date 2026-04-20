from abc import ABC, abstractmethod

from app.models.llm import LLMRequest, LLMResult


class BaseLLMService(ABC):
    provider_name: str

    @abstractmethod
    async def generate(self, request: LLMRequest) -> LLMResult:
        """Generate the assistant response for a conversation turn."""
