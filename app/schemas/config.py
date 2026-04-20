from pydantic import BaseModel

from app.core.config import Settings


class PublicConfig(BaseModel):
    app_name: str
    debug: bool
    stt_provider: str
    llm_provider: str
    tts_provider: str
    model_name: str
    persona_name: str
    memory_max_turns: int
    ws_max_message_size: int

    @classmethod
    def from_settings(cls, settings: Settings) -> "PublicConfig":
        return cls(
            app_name=settings.APP_NAME,
            debug=settings.DEBUG,
            stt_provider=settings.STT_PROVIDER,
            llm_provider=settings.LLM_PROVIDER,
            tts_provider=settings.TTS_PROVIDER,
            model_name=settings.MODEL_NAME,
            persona_name=settings.PERSONA_NAME,
            memory_max_turns=settings.MEMORY_MAX_TURNS,
            ws_max_message_size=settings.WS_MAX_MESSAGE_SIZE,
        )
