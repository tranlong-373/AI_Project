from app.core.config import Settings
from app.core.exceptions import ProviderConfigurationError
from app.models.audio import TTSRequest, TTSResult
from app.services.tts.base import BaseTTSService


class VietnameseTTSService(BaseTTSService):
    provider_name = "vietnamese_tts"

    def __init__(self, settings: Settings) -> None:
        self._settings = settings

    async def synthesize(self, request: TTSRequest) -> TTSResult:
        raise ProviderConfigurationError(
            "VietnameseTTSService is a provider skeleton. TODO: connect a Vietnamese "
            "TTS engine such as FPT.AI, Zalo AI, Vbee, or a self-hosted model."
        )
