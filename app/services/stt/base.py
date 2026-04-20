from abc import ABC, abstractmethod

from app.models.audio import STTRequest, STTResult


class BaseSTTService(ABC):
    provider_name: str

    @abstractmethod
    async def transcribe(self, request: STTRequest) -> STTResult:
        """Convert one completed audio utterance into text."""
