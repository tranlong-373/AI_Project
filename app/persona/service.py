import logging
from functools import cached_property

from app.core.config import Settings
from app.models.messages import ChatMessage

logger = logging.getLogger(__name__)


class PersonaService:
    def __init__(self, settings: Settings) -> None:
        self._settings = settings

    @cached_property
    def persona_prompt(self) -> str:
        prompt_path = self._settings.persona_prompt_path
        try:
            return prompt_path.read_text(encoding="utf-8").strip()
        except FileNotFoundError:
            logger.warning("Persona prompt not found: %s", prompt_path)
            return _fallback_persona_prompt()

    def build_system_prompt(
        self,
        *,
        session_id: str,
        recent_messages: list[ChatMessage],
        long_term_facts: list[str] | None = None,
        memory_summary: str | None = None,
    ) -> str:
        facts_block = ""
        if long_term_facts:
            facts = "\n".join(f"- {fact}" for fact in long_term_facts)
            facts_block = f"\n\nThông tin nhớ lâu về session {session_id}:\n{facts}"

        summary_block = ""
        if memory_summary:
            summary_block = f"\n\n{memory_summary}"

        turn_hint = (
            "\n\nNgữ cảnh kỹ thuật: bạn đang trả lời qua realtime voice, "
            "nên ưu tiên phản hồi đủ ý, ít lan man, dễ đọc thành tiếng."
        )
        if not recent_messages:
            turn_hint += "\nĐây là lượt đầu hoặc session vừa reset."

        return f"{self.persona_prompt}{facts_block}{summary_block}{turn_hint}"


def _fallback_persona_prompt() -> str:
    return (
        "Bạn là một AI voice streamer tiếng Việt: thân thiện, tinh nghịch vừa đủ, "
        "trả lời tự nhiên và ưu tiên câu ngắn để phát giọng nói realtime."
    )
