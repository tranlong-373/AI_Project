from dataclasses import dataclass
from functools import lru_cache

from app.core.config import Settings, get_settings
from app.memory import InMemoryLongTermMemoryStore, MemoryService
from app.persona import PersonaService
from app.realtime import AudioStreamService, RealtimeOrchestrator
from app.services.factories import create_llm_service, create_stt_service, create_tts_service
from app.services.session_service import SessionService


@dataclass(frozen=True)
class ServiceContainer:
    settings: Settings
    session_service: SessionService
    memory_service: MemoryService
    long_term_memory: InMemoryLongTermMemoryStore
    persona_service: PersonaService
    audio_stream_service: AudioStreamService
    orchestrator: RealtimeOrchestrator


@lru_cache
def get_container() -> ServiceContainer:
    settings = get_settings()
    session_service = SessionService()
    memory_service = MemoryService(max_turns=settings.MEMORY_MAX_TURNS)
    long_term_memory = InMemoryLongTermMemoryStore()
    persona_service = PersonaService(settings)
    audio_stream_service = AudioStreamService(
        max_buffer_bytes=settings.WS_MAX_MESSAGE_SIZE,
        min_audio_bytes=settings.AUDIO_MIN_BYTES_TO_TRANSCRIBE,
    )
    orchestrator = RealtimeOrchestrator(
        settings=settings,
        session_service=session_service,
        memory_service=memory_service,
        long_term_memory=long_term_memory,
        persona_service=persona_service,
        audio_stream_service=audio_stream_service,
        stt_service=create_stt_service(settings),
        llm_service=create_llm_service(settings),
        tts_service=create_tts_service(settings),
    )
    return ServiceContainer(
        settings=settings,
        session_service=session_service,
        memory_service=memory_service,
        long_term_memory=long_term_memory,
        persona_service=persona_service,
        audio_stream_service=audio_stream_service,
        orchestrator=orchestrator,
    )
