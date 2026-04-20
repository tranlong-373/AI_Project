from app.core.config import Settings
from app.services.llm import (
    BaseLLMService,
    HuggingFaceLLMService,
    MockLLMService,
    OpenAICompatibleLLMService,
)
from app.services.stt import BaseSTTService, FasterWhisperSTTService, MockSTTService
from app.services.tts import (
    BaseTTSService,
    MockTTSService,
    VietnameseTTSService,
    XTTSService,
)


def create_stt_service(settings: Settings) -> BaseSTTService:
    if settings.STT_PROVIDER == "mock":
        return MockSTTService(settings)
    if settings.STT_PROVIDER == "faster_whisper":
        return FasterWhisperSTTService(settings)
    raise ValueError(f"Unsupported STT provider: {settings.STT_PROVIDER}")


def create_llm_service(settings: Settings) -> BaseLLMService:
    if settings.LLM_PROVIDER == "mock":
        return MockLLMService(settings)
    if settings.LLM_PROVIDER == "openai_compatible":
        return OpenAICompatibleLLMService(settings)
    if settings.LLM_PROVIDER == "huggingface":
        return HuggingFaceLLMService(settings)
    raise ValueError(f"Unsupported LLM provider: {settings.LLM_PROVIDER}")


def create_tts_service(settings: Settings) -> BaseTTSService:
    if settings.TTS_PROVIDER == "mock":
        return MockTTSService(settings)
    if settings.TTS_PROVIDER == "vietnamese_tts":
        return VietnameseTTSService(settings)
    if settings.TTS_PROVIDER == "xtts":
        return XTTSService(settings)
    raise ValueError(f"Unsupported TTS provider: {settings.TTS_PROVIDER}")
