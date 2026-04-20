import json
import logging
from json import JSONDecodeError
from typing import Any

from fastapi import APIRouter, Depends, WebSocket
from pydantic import ValidationError
from starlette.websockets import WebSocketDisconnect

from app.core.dependencies import ServiceContainer, get_container
from app.core.exceptions import AppError
from app.models.realtime import VoiceTurnResult
from app.schemas.websocket import VoiceWebSocketMessage
from app.utils.audio import decode_audio_base64, encode_audio_base64

logger = logging.getLogger(__name__)
router = APIRouter(tags=["voice"])


@router.websocket("/ws/voice")
async def voice_websocket(
    websocket: WebSocket,
    container: ServiceContainer = Depends(get_container),
) -> None:
    await websocket.accept()
    session_id = container.orchestrator.start_session(
        websocket.query_params.get("session_id"),
        {"source": "websocket"},
    )
    await websocket.send_json({"type": "session.ready", "session_id": session_id})

    try:
        while True:
            raw_message = await websocket.receive()
            if raw_message.get("type") == "websocket.disconnect":
                break

            if raw_message.get("bytes") is not None:
                session_id = await _handle_binary_audio(
                    websocket=websocket,
                    container=container,
                    session_id=session_id,
                    chunk=raw_message["bytes"],
                )
                continue

            text_payload = raw_message.get("text")
            if text_payload is None:
                continue

            session_id = await _handle_text_payload(
                websocket=websocket,
                container=container,
                active_session_id=session_id,
                payload=text_payload,
            )
    except WebSocketDisconnect:
        logger.info("WebSocket disconnected session=%s", session_id)
    finally:
        try:
            container.session_service.close_session(session_id)
        except AppError:
            pass


async def _handle_binary_audio(
    *,
    websocket: WebSocket,
    container: ServiceContainer,
    session_id: str,
    chunk: bytes,
) -> str:
    if len(chunk) > container.settings.WS_MAX_MESSAGE_SIZE:
        await _send_error(websocket, "audio_chunk_too_large", "Audio chunk too large.")
        return session_id

    buffered_bytes = await container.orchestrator.accept_audio_chunk(
        session_id=session_id,
        chunk=chunk,
        metadata={"transport": "binary"},
    )
    await websocket.send_json(
        {
            "type": "audio.chunk.accepted",
            "session_id": session_id,
            "buffered_bytes": buffered_bytes,
        }
    )
    return session_id


async def _handle_text_payload(
    *,
    websocket: WebSocket,
    container: ServiceContainer,
    active_session_id: str,
    payload: str,
) -> str:
    if len(payload.encode("utf-8")) > container.settings.WS_MAX_MESSAGE_SIZE:
        await _send_error(websocket, "message_too_large", "WebSocket message too large.")
        return active_session_id

    try:
        parsed = json.loads(payload)
    except JSONDecodeError:
        parsed = {"type": "text.message", "text": payload}

    try:
        message = VoiceWebSocketMessage.model_validate(parsed)
    except ValidationError as exc:
        await _send_error(websocket, "invalid_message", exc.errors())
        return active_session_id

    session_id = message.session_id or active_session_id
    try:
        if message.type == "session.start":
            new_session_id = container.orchestrator.start_session(
                message.session_id,
                message.metadata,
            )
            await websocket.send_json(
                {"type": "session.ready", "session_id": new_session_id}
            )
            return new_session_id
        elif message.type == "session.reset":
            container.orchestrator.reset_session(session_id)
            await websocket.send_json({"type": "session.reset", "session_id": session_id})
        elif message.type == "audio.chunk":
            if not message.audio:
                await _send_error(websocket, "missing_audio", "audio field is required.")
                return session_id
            chunk = decode_audio_base64(message.audio)
            buffered_bytes = await container.orchestrator.accept_audio_chunk(
                session_id=session_id,
                chunk=chunk,
                metadata=message.metadata,
            )
            await websocket.send_json(
                {
                    "type": "audio.chunk.accepted",
                    "session_id": session_id,
                    "buffered_bytes": buffered_bytes,
                }
            )
        elif message.type == "audio.end":
            result = await container.orchestrator.finish_audio_turn(
                session_id=session_id,
                mime_type=message.mime_type,
                metadata=message.metadata,
            )
            await _send_turn_result(websocket, result)
        elif message.type == "text.message":
            if not message.text:
                await _send_error(websocket, "missing_text", "text field is required.")
                return session_id
            result = await container.orchestrator.handle_text_turn(
                text=message.text,
                session_id=session_id,
                metadata=message.metadata,
            )
            await _send_turn_result(websocket, result)
        elif message.type == "ping":
            await websocket.send_json({"type": "pong", "session_id": session_id})
    except AppError as exc:
        await _send_error(websocket, exc.code, exc.message)
    except Exception as exc:
        logger.exception("Unhandled WebSocket error")
        await _send_error(websocket, "internal_error", str(exc))
    return session_id


async def _send_turn_result(websocket: WebSocket, result: VoiceTurnResult) -> None:
    await websocket.send_json(
        {
            "type": "transcript",
            "session_id": result.session_id,
            "text": result.transcript,
            "stt_provider": result.stt_provider,
        }
    )
    await websocket.send_json(
        {
            "type": "assistant.message",
            "session_id": result.session_id,
            "text": result.assistant_text,
            "audio_base64": encode_audio_base64(result.audio_bytes),
            "audio_mime_type": result.audio_mime_type,
            "audio_sample_rate": result.audio_sample_rate,
            "llm_provider": result.llm_provider,
            "tts_provider": result.tts_provider,
        }
    )


async def _send_error(websocket: WebSocket, code: str, detail: Any) -> None:
    await websocket.send_json({"type": "error", "code": code, "detail": detail})
