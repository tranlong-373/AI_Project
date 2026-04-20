from app.core.config import Settings
from app.core.exceptions import ProviderConfigurationError
from app.models.audio import TTSRequest, TTSResult
from app.services.tts.base import BaseTTSService


class XTTSService(BaseTTSService):
    provider_name = "xtts"

    def __init__(self, settings: Settings) -> None:
        self._settings = settings

    async def synthesize(self, request: TTSRequest) -> TTSResult:
        raise ProviderConfigurationError(
            "XTTSService is a phase-2 skeleton. TODO: load XTTS, configure voice "
            "cloning samples, and stream generated chunks."
        )
