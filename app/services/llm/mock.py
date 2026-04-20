from app.core.config import Settings
from app.models.llm import LLMRequest, LLMResult
from app.services.llm.base import BaseLLMService


class MockLLMService(BaseLLMService):
    provider_name = "mock"

    def __init__(self, settings: Settings) -> None:
        self._settings = settings

    async def generate(self, request: LLMRequest) -> LLMResult:
        last_user_text = next(
            (
                message.content
                for message in reversed(request.messages)
                if message.role == "user"
            ),
            "",
        )
        if not last_user_text:
            text = "Mình đang nghe đây. Nói thêm một chút nữa nhé."
        else:
            text = (
                "Nghe rõ nha. Bạn vừa nói: "
                f"'{last_user_text[:180]}'. "
                "Hiện mình đang chạy mock LLM, nhưng pipeline hội thoại đã sẵn sàng."
            )
        return LLMResult(
            text=text,
            provider=self.provider_name,
            model=self._settings.LLM_MODEL_NAME,
            usage={"mock": True},
        )
