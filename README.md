# Vietnamese AI Voice Agent

Codebase backend cho một AI voice agent tiếng Việt theo phong cách AI streamer: nhận audio realtime qua WebSocket, chuyển STT, gọi LLM theo persona, tạo TTS, trả text và audio cho client.

Phase 1 tập trung vào kiến trúc sạch và MVP mock chạy được end-to-end. Các provider thật đã có interface/skeleton để thay sau.

## Architecture

Luồng chính:

1. Client mở WebSocket `/ws/voice`.
2. Client gửi metadata session hoặc dùng session mặc định.
3. Client gửi audio chunks bằng binary frame hoặc JSON base64.
4. Backend gom audio trong `AudioStreamService`.
5. `audio.end` trigger STT.
6. Transcript được lưu vào short-term memory.
7. `PersonaService` build system prompt từ persona + memory.
8. `LLMService` sinh response.
9. Response được lưu lại vào history.
10. `TTSService` tạo audio.
11. Backend gửi transcript, assistant text và audio base64 về client.

## Folder Structure

```text
.
├── app/
│   ├── api/
│   │   ├── chat.py
│   │   ├── config.py
│   │   ├── health.py
│   │   ├── routes.py
│   │   ├── sessions.py
│   │   └── websocket.py
│   ├── core/
│   │   ├── config.py
│   │   ├── dependencies.py
│   │   ├── exceptions.py
│   │   └── logging.py
│   ├── memory/
│   │   └── service.py
│   ├── models/
│   │   ├── audio.py
│   │   ├── llm.py
│   │   ├── messages.py
│   │   ├── realtime.py
│   │   └── session.py
│   ├── persona/
│   │   ├── prompts/
│   │   │   └── vietnamese_streamer.md
│   │   └── service.py
│   ├── realtime/
│   │   ├── audio_stream.py
│   │   └── orchestrator.py
│   ├── schemas/
│   ├── services/
│   │   ├── llm/
│   │   ├── stt/
│   │   ├── tts/
│   │   ├── factories.py
│   │   └── session_service.py
│   ├── utils/
│   └── main.py
├── client/
│   └── index.html
├── tests/
├── .env.example
├── requirements.txt
└── README.md
```

## Setup

```bash
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

## Run Backend

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

Endpoints:

- `GET /health`
- `GET /config`
- `POST /chat/text`
- `POST /session/create`
- `POST /session/reset`
- `WS /ws/voice`

## Run Client

Sau khi backend chạy:

```text
http://localhost:8000/client/index.html
```

Client hỗ trợ:

- Kết nối WebSocket.
- Gửi text turn để test nhanh.
- Gửi microphone chunks qua JSON base64.
- Phát audio WAV mock trả về.

## WebSocket Protocol

Start/reset:

```json
{"type":"session.start","metadata":{"source":"browser"}}
{"type":"session.reset","session_id":"session_x"}
```

Text test:

```json
{"type":"text.message","session_id":"session_x","text":"Xin chào Miu"}
```

Audio:

```json
{"type":"audio.chunk","session_id":"session_x","mime_type":"audio/webm","audio":"...base64..."}
{"type":"audio.end","session_id":"session_x","mime_type":"audio/webm"}
```

Server response:

```json
{"type":"transcript","session_id":"session_x","text":"..."}
{"type":"assistant.message","session_id":"session_x","text":"...","audio_base64":"...","audio_mime_type":"audio/wav"}
```

## Env Config

Các biến chính nằm trong `.env.example`:

- `STT_PROVIDER`: `mock` hoặc `faster_whisper`
- `LLM_PROVIDER`: `mock`, `openai_compatible`, `huggingface`
- `TTS_PROVIDER`: `mock`, `vietnamese_tts`, `xtts`
- `PERSONA_NAME`: prompt trong `app/persona/prompts`
- `MEMORY_MAX_TURNS`: số lượt hội thoại gần nhất giữ trong RAM
- `WS_MAX_MESSAGE_SIZE`: giới hạn buffer WebSocket/audio

## Current Limitations

- `MockSTTService` không nhận diện giọng nói thật; nó trả transcript mock hoặc `metadata.mock_transcript`.
- `MockTTSService` tạo WAV tone để kiểm thử playback, chưa nói tiếng Việt thật.
- VAD hiện là trigger thủ công qua `audio.end`.
- Long-term memory mới là in-memory placeholder.
- Streaming LLM/TTS và interruption chưa bật trong phase 1.

## Provider Roadmap

- STT: tích hợp `FasterWhisperSTTService` với model local và VAD tốt hơn.
- LLM: dùng `OpenAICompatibleLLMService` hoặc self-hosted endpoint.
- TTS: tích hợp Vietnamese TTS cloud hoặc XTTS local.
- Realtime: partial STT, streaming TTS, interruption/cancel current speech.
- Product: OBS/Twitch chat integration, emotion tags, tool calling, avatar events.

## Testing

```bash
pytest
```

Các test hiện có bao phủ config, session, memory, persona, mock STT/LLM/TTS và orchestration.

## Notes

- [Thảo luận dự án model AI](docs/project-discussion.md)
- GitNexus index trong repo hiện có, nhưng nếu thay đổi lớn hoặc commit xong thì chạy lại `npx gitnexus analyze` khi môi trường Node hỗ trợ.
