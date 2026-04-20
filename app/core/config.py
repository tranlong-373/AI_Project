from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


STTProvider = Literal["mock", "faster_whisper"]
LLMProvider = Literal["mock", "openai_compatible", "huggingface"]
TTSProvider = Literal["mock", "vietnamese_tts", "xtts"]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    APP_NAME: str = "Vietnamese AI Voice Agent"
    DEBUG: bool = False
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    LOG_LEVEL: str = "INFO"
    CORS_ORIGINS: str = "*"

    WS_MAX_MESSAGE_SIZE: int = 5 * 1024 * 1024
    AUDIO_SAMPLE_RATE: int = 16_000
    AUDIO_CHANNELS: int = 1
    AUDIO_MIN_BYTES_TO_TRANSCRIBE: int = 256
    AUDIO_UTTERANCE_TIMEOUT_SECONDS: float = 1.2

    STT_PROVIDER: STTProvider = "mock"
    LLM_PROVIDER: LLMProvider = "mock"
    TTS_PROVIDER: TTSProvider = "mock"
    MODEL_NAME: str = "mock-vi-agent"
    STT_MODEL_NAME: str = "mock-stt"
    LLM_MODEL_NAME: str = "mock-llm"
    TTS_MODEL_NAME: str = "mock-tts"

    PERSONA_NAME: str = "vietnamese_streamer"
    MEMORY_MAX_TURNS: int = 20
    LONG_TERM_MEMORY_ENABLED: bool = False

    MOCK_STT_TRANSCRIPT: str = (
        "Mình nghe thấy bạn nói gì đó, nhưng STT mock chưa hiểu nội dung thật."
    )

    OPENAI_BASE_URL: str = "https://api.openai.com/v1"
    OPENAI_API_KEY: str = ""
    OPENAI_MODEL: str = "gpt-4o-mini"
    OPENAI_TIMEOUT_SECONDS: int = 30

    HF_API_URL: str = ""
    HF_API_TOKEN: str = ""
    HF_MODEL: str = ""

    @property
    def persona_prompt_path(self) -> Path:
        return (
            Path(__file__).resolve().parents[1]
            / "persona"
            / "prompts"
            / f"{self.PERSONA_NAME}.md"
        )

    @property
    def memory_max_messages(self) -> int:
        return self.MEMORY_MAX_TURNS * 2

    @property
    def cors_origins(self) -> list[str]:
        if self.CORS_ORIGINS.strip() == "*":
            return ["*"]
        return [
            origin.strip()
            for origin in self.CORS_ORIGINS.split(",")
            if origin.strip()
        ]


@lru_cache
def get_settings() -> Settings:
    return Settings()
