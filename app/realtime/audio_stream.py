from collections import defaultdict
from typing import Any

from app.core.exceptions import AudioBufferTooLargeError, EmptyAudioError
from app.models.audio import AudioSegment


class AudioStreamService:
    def __init__(self, *, max_buffer_bytes: int, min_audio_bytes: int) -> None:
        self._max_buffer_bytes = max_buffer_bytes
        self._min_audio_bytes = min_audio_bytes
        self._buffers: dict[str, bytearray] = defaultdict(bytearray)
        self._metadata: dict[str, dict[str, Any]] = defaultdict(dict)

    def start_session(self, session_id: str) -> None:
        self._buffers.setdefault(session_id, bytearray())

    def append_chunk(
        self,
        session_id: str,
        chunk: bytes,
        *,
        metadata: dict[str, Any] | None = None,
    ) -> int:
        buffer = self._buffers[session_id]
        if len(buffer) + len(chunk) > self._max_buffer_bytes:
            raise AudioBufferTooLargeError(
                f"Audio buffer for {session_id} exceeded {self._max_buffer_bytes} bytes."
            )
        buffer.extend(chunk)
        if metadata:
            self._metadata[session_id].update(metadata)
        return len(buffer)

    def finish_utterance(
        self,
        session_id: str,
        *,
        mime_type: str,
        language: str = "vi",
        metadata: dict[str, Any] | None = None,
    ) -> AudioSegment:
        buffer = self._buffers.get(session_id)
        if not buffer or len(buffer) < self._min_audio_bytes:
            raise EmptyAudioError("Not enough audio received to transcribe.")

        merged_metadata = dict(self._metadata.get(session_id, {}))
        if metadata:
            merged_metadata.update(metadata)

        audio_bytes = bytes(buffer)
        self.clear_session(session_id)
        return AudioSegment(
            session_id=session_id,
            audio_bytes=audio_bytes,
            mime_type=mime_type,
            language=language,
            metadata=merged_metadata,
        )

    def clear_session(self, session_id: str) -> None:
        self._buffers.pop(session_id, None)
        self._metadata.pop(session_id, None)
