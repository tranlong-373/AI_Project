from abc import ABC, abstractmethod
from collections import defaultdict, deque
from typing import Any

from app.models.messages import ChatMessage


class BaseMemoryService(ABC):
    @abstractmethod
    def add_user_message(
        self, session_id: str, content: str, metadata: dict[str, Any] | None = None
    ) -> ChatMessage:
        """Persist one user message in short-term memory."""

    @abstractmethod
    def add_assistant_message(
        self, session_id: str, content: str, metadata: dict[str, Any] | None = None
    ) -> ChatMessage:
        """Persist one assistant message in short-term memory."""

    @abstractmethod
    def get_recent_messages(
        self, session_id: str, limit: int | None = None
    ) -> list[ChatMessage]:
        """Return recent messages for prompt construction."""

    @abstractmethod
    def summarize_if_needed(self, session_id: str) -> str | None:
        """Return a compact summary when memory grows past the active window."""

    @abstractmethod
    def clear_session(self, session_id: str) -> None:
        """Clear all short-term memory for a session."""


class MemoryService(BaseMemoryService):
    def __init__(self, max_turns: int = 20) -> None:
        self._max_messages = max_turns * 2
        self._messages: dict[str, deque[ChatMessage]] = defaultdict(self._new_buffer)

    def _new_buffer(self) -> deque[ChatMessage]:
        return deque(maxlen=self._max_messages)

    def add_user_message(
        self, session_id: str, content: str, metadata: dict[str, Any] | None = None
    ) -> ChatMessage:
        message = ChatMessage.user(content, metadata)
        self._messages[session_id].append(message)
        return message

    def add_assistant_message(
        self, session_id: str, content: str, metadata: dict[str, Any] | None = None
    ) -> ChatMessage:
        message = ChatMessage.assistant(content, metadata)
        self._messages[session_id].append(message)
        return message

    def get_recent_messages(
        self, session_id: str, limit: int | None = None
    ) -> list[ChatMessage]:
        messages = list(self._messages.get(session_id, []))
        if limit is None:
            return messages
        return messages[-limit:]

    def summarize_if_needed(self, session_id: str) -> str | None:
        messages = self.get_recent_messages(session_id)
        if len(messages) < self._max_messages:
            return None
        first = messages[0].content[:80]
        last = messages[-1].content[:80]
        return (
            "Tóm tắt ngắn hạn hiện tại: cuộc trò chuyện đang tiếp diễn; "
            f"mở đầu gần nhất: '{first}', lượt mới nhất: '{last}'."
        )

    def clear_session(self, session_id: str) -> None:
        self._messages.pop(session_id, None)


class BaseLongTermMemoryStore(ABC):
    @abstractmethod
    def save_fact(self, session_id: str, fact: str) -> None:
        """Store one durable fact for future sessions."""

    @abstractmethod
    def get_facts(self, session_id: str, limit: int = 10) -> list[str]:
        """Return durable facts relevant to a session."""

    @abstractmethod
    def clear(self, session_id: str) -> None:
        """Clear durable facts for a session."""


class InMemoryLongTermMemoryStore(BaseLongTermMemoryStore):
    def __init__(self) -> None:
        self._facts: dict[str, list[str]] = defaultdict(list)

    def save_fact(self, session_id: str, fact: str) -> None:
        cleaned = fact.strip()
        if cleaned:
            self._facts[session_id].append(cleaned)

    def get_facts(self, session_id: str, limit: int = 10) -> list[str]:
        return self._facts.get(session_id, [])[-limit:]

    def clear(self, session_id: str) -> None:
        self._facts.pop(session_id, None)
