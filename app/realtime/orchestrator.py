import logging
from typing import Any

from app.core.config import Settings
from app.memory import BaseLongTermMemoryStore, BaseMemoryService
from app.models.audio import STTRequest, TTSRequest
from app.models.llm import LLMRequest
from app.models.messages import ChatMessage
from app.models.realtime import VoiceTurnResult
from app.persona import PersonaService
from app.realtime.audio_stream import AudioStreamService
from app.services.llm import BaseLLMService
from app.services.session_service import SessionService
from app.services.stt import BaseSTTService
from app.services.tts import BaseTTSService

logger = logging.getLogger(__name__)


class RealtimeOrchestrator:
    def __init__(
        self,
        *,
        settings: Settings,
        session_service: SessionService,
        memory_service: BaseMemoryService,
        long_term_memory: BaseLongTermMemoryStore,
        persona_service: PersonaService,
        audio_stream_service: AudioStreamService,
        stt_service: BaseSTTService,
        llm_service: BaseLLMService,
        tts_service: BaseTTSService,
    ) -> None:
        self._settings = settings
        self._sessions = session_service
        self._memory = memory_service
        self._long_term_memory = long_term_memory
        self._persona = persona_service
        self._audio_stream = audio_stream_service
        self._stt = stt_service
        self._llm = llm_service
        self._tts = tts_service

    def start_session(
        self, session_id: str | None = None, metadata: dict[str, Any] | None = None
    ) -> str:
        session = self._sessions.ensure_session(session_id, metadata)
        self._audio_stream.start_session(session.session_id)
        return session.session_id

    def reset_session(self, session_id: str) -> None:
        self._sessions.reset_session(session_id)
        self._memory.clear_session(session_id)
        self._long_term_memory.clear(session_id)
        self._audio_stream.clear_session(session_id)

    async def accept_audio_chunk(
        self,
        *,
        session_id: str,
        chunk: bytes,
        metadata: dict[str, Any] | None = None,
    ) -> int:
        self._sessions.touch(session_id)
        return self._audio_stream.append_chunk(
            session_id,
            chunk,
            metadata=metadata,
        )

    async def finish_audio_turn(
        self,
        *,
        session_id: str,
        mime_type: str,
        language: str = "vi",
        metadata: dict[str, Any] | None = None,
    ) -> VoiceTurnResult:
        segment = self._audio_stream.finish_utterance(
            session_id,
            mime_type=mime_type,
            language=language,
            metadata=metadata,
        )
        stt_result = await self._stt.transcribe(
            STTRequest(
                session_id=session_id,
                audio_bytes=segment.audio_bytes,
                mime_type=segment.mime_type,
                language=segment.language,
                metadata=segment.metadata,
            )
        )
        return await self._respond_to_user_text(
            session_id=session_id,
            user_text=stt_result.text,
            source="voice",
            stt_provider=stt_result.provider,
            metadata={"stt_model": stt_result.model},
        )

    async def handle_text_turn(
        self,
        *,
        text: str,
        session_id: str | None = None,
        metadata: dict[str, Any] | None = None,
    ) -> VoiceTurnResult:
        resolved_session_id = self.start_session(session_id, metadata)
        return await self._respond_to_user_text(
            session_id=resolved_session_id,
            user_text=text,
            source="text",
            stt_provider=None,
            metadata=metadata,
        )

    async def _respond_to_user_text(
        self,
        *,
        session_id: str,
        user_text: str,
        source: str,
        stt_provider: str | None,
        metadata: dict[str, Any] | None = None,
    ) -> VoiceTurnResult:
        cleaned_text = user_text.strip()
        self._memory.add_user_message(
            session_id,
            cleaned_text,
            metadata={"source": source, **(metadata or {})},
        )

        recent_messages = self._memory.get_recent_messages(
            session_id,
            limit=self._settings.memory_max_messages,
        )
        system_prompt = self._persona.build_system_prompt(
            session_id=session_id,
            recent_messages=recent_messages,
            long_term_facts=self._long_term_memory.get_facts(session_id),
            memory_summary=self._memory.summarize_if_needed(session_id),
        )
        llm_result = await self._llm.generate(
            LLMRequest(
                session_id=session_id,
                messages=[ChatMessage.system(system_prompt), *recent_messages],
            )
        )
        assistant_text = llm_result.text.strip()
        self._memory.add_assistant_message(
            session_id,
            assistant_text,
            metadata={"llm_provider": llm_result.provider, "llm_model": llm_result.model},
        )
        self._sessions.increment_turn(session_id)

        tts_result = await self._tts.synthesize(
            TTSRequest(session_id=session_id, text=assistant_text, language="vi")
        )
        logger.info(
            "Completed turn session=%s source=%s stt=%s llm=%s tts=%s",
            session_id,
            source,
            stt_provider,
            llm_result.provider,
            tts_result.provider,
        )
        return VoiceTurnResult(
            session_id=session_id,
            transcript=cleaned_text,
            assistant_text=assistant_text,
            audio_bytes=tts_result.audio_bytes,
            audio_mime_type=tts_result.mime_type,
            audio_sample_rate=tts_result.sample_rate,
            stt_provider=stt_provider,
            llm_provider=llm_result.provider,
            tts_provider=tts_result.provider,
        )
