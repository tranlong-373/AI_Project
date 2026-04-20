from app.core.config import Settings
from app.schemas.config import PublicConfig


def test_settings_defaults_load() -> None:
    settings = Settings(_env_file=None)

    assert settings.APP_NAME
    assert settings.STT_PROVIDER == "mock"
    assert settings.LLM_PROVIDER == "mock"
    assert settings.TTS_PROVIDER == "mock"
    assert settings.cors_origins == ["*"]
    assert settings.memory_max_messages == settings.MEMORY_MAX_TURNS * 2


def test_public_config_hides_secrets(settings: Settings) -> None:
    public_config = PublicConfig.from_settings(settings)

    dumped = public_config.model_dump()
    assert "OPENAI_API_KEY" not in dumped
    assert public_config.persona_name == settings.PERSONA_NAME
