import httpx

from app.core.config import Settings
from app.core.exceptions import ProviderConfigurationError
from app.models.llm import LLMRequest, LLMResult
from app.services.llm.base import BaseLLMService


class OpenAICompatibleLLMService(BaseLLMService):
    provider_name = "openai_compatible"

    def __init__(self, settings: Settings) -> None:
        self._settings = settings

    async def generate(self, request: LLMRequest) -> LLMResult:
        if not self._settings.OPENAI_API_KEY:
            raise ProviderConfigurationError(
                "OPENAI_API_KEY is required for LLM_PROVIDER=openai_compatible."
            )

        url = f"{self._settings.OPENAI_BASE_URL.rstrip('/')}/chat/completions"
        payload: dict[str, object] = {
            "model": self._settings.OPENAI_MODEL,
            "messages": request.to_openai_messages(),
            "temperature": request.temperature,
        }
        if request.max_tokens is not None:
            payload["max_tokens"] = request.max_tokens

        async with httpx.AsyncClient(
            timeout=self._settings.OPENAI_TIMEOUT_SECONDS
        ) as client:
            response = await client.post(
                url,
                headers={"Authorization": f"Bearer {self._settings.OPENAI_API_KEY}"},
                json=payload,
            )
            response.raise_for_status()
            data = response.json()

        message = data["choices"][0]["message"]
        return LLMResult(
            text=str(message["content"]).strip(),
            provider=self.provider_name,
            model=self._settings.OPENAI_MODEL,
            usage=data.get("usage", {}),
        )
