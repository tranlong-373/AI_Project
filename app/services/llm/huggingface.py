from app.core.config import Settings
from app.core.exceptions import ProviderConfigurationError
from app.models.llm import LLMRequest, LLMResult
from app.services.llm.base import BaseLLMService


class HuggingFaceLLMService(BaseLLMService):
    provider_name = "huggingface"

    def __init__(self, settings: Settings) -> None:
        self._settings = settings

    async def generate(self, request: LLMRequest) -> LLMResult:
        raise ProviderConfigurationError(
            "HuggingFaceLLMService is a phase-2 skeleton. TODO: integrate "
            "Text Generation Inference, Inference Endpoints, or a local Transformers runtime."
        )
