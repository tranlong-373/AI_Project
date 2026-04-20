from app.core.config import Settings
from app.models.messages import ChatMessage
from app.persona import PersonaService


def test_persona_prompt_loads_from_file(settings: Settings) -> None:
    persona = PersonaService(settings)

    prompt = persona.persona_prompt

    assert "Miu" in prompt
    assert "tiếng Việt" in prompt


def test_system_prompt_includes_memory_context(settings: Settings) -> None:
    persona = PersonaService(settings)

    prompt = persona.build_system_prompt(
        session_id="s1",
        recent_messages=[ChatMessage.user("Xin chào")],
        long_term_facts=["Người dùng thích câu trả lời ngắn."],
        memory_summary="Tóm tắt ngắn hạn.",
    )

    assert "Người dùng thích câu trả lời ngắn." in prompt
    assert "Tóm tắt ngắn hạn." in prompt
