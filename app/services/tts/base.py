from abc import ABC, abstractmethod

from app.models.audio import TTSRequest, TTSResult


class BaseTTSService(ABC):
    provider_name: str

    @abstractmethod
    async def synthesize(self, request: TTSRequest) -> TTSResult:
        """Convert assistant text into audio bytes."""
