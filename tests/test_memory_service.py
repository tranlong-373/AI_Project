from app.memory import InMemoryLongTermMemoryStore, MemoryService


def test_memory_keeps_recent_messages() -> None:
    memory = MemoryService(max_turns=2)

    memory.add_user_message("s1", "u1")
    memory.add_assistant_message("s1", "a1")
    memory.add_user_message("s1", "u2")
    memory.add_assistant_message("s1", "a2")
    memory.add_user_message("s1", "u3")

    messages = memory.get_recent_messages("s1")
    assert len(messages) == 4
    assert messages[0].content == "a1"
    assert messages[-1].content == "u3"


def test_memory_clear_session() -> None:
    memory = MemoryService(max_turns=10)
    memory.add_user_message("s1", "hello")

    memory.clear_session("s1")

    assert memory.get_recent_messages("s1") == []


def test_in_memory_long_term_store() -> None:
    store = InMemoryLongTermMemoryStore()
    store.save_fact("s1", "Người dùng thích nói chuyện bằng tiếng Việt.")

    assert store.get_facts("s1") == ["Người dùng thích nói chuyện bằng tiếng Việt."]

    store.clear("s1")
    assert store.get_facts("s1") == []
