 # Vietnamese Realtime AI Voice Agent - Core Project Document

## 1. Project Overview

This project aims to build a Vietnamese realtime AI voice agent inspired by streamer-style AI personalities such as Neuro-sama.

The system should be capable of:
- receiving user speech input
- transcribing speech to text
- generating contextual conversational responses
- converting responses back to Vietnamese speech
- maintaining a consistent persona
- supporting session-based multi-turn conversation
- operating in a modular, extensible architecture

The main goal of phase 1 is to build a clean MVP architecture that works end-to-end and is easy to upgrade.

---

## 2. Product Vision

The final product should feel like a realtime AI companion or AI streamer personality:
- natural conversational behavior
- low-latency interaction
- stable personality
- ability to remember recent context
- ability to be upgraded with streaming, interruption handling, and tool-use later

This project is not just a chatbot wrapper.
It is a realtime voice AI system.

---

## 3. Core Functional Requirements

### 3.1 Realtime Voice Interaction
The system must:
- accept input from a microphone or simulated input
- process incoming data incrementally or turn-based
- convert speech to text
- generate an answer from a language model
- synthesize answer text into Vietnamese speech
- return both text and audio output

### 3.2 Session-based Conversation
The system must support:
- unique session IDs
- storing short-term conversation history
- retrieving recent messages for context
- resetting a session

### 3.3 Persona Consistency
The AI must:
- speak in Vietnamese
- sound natural, not robotic
- maintain a playful, friendly, witty personality
- remain consistent across turns

### 3.4 Extensibility
The system architecture must allow future upgrades such as:
- streaming STT
- streaming TTS
- interruption handling
- long-term memory
- tool calling
- external integrations (OBS, Twitch, Discord)

---

## 4. Non-Functional Requirements

- clean architecture
- modular design
- easy provider swapping
- good code readability
- robust error handling
- async-friendly backend
- suitable for local development and future deployment

---

## 5. High-Level Architecture

The system contains the following main components:

### 5.1 Client Layer
Responsible for:
- capturing user audio
- sending realtime events to backend
- receiving text/audio responses
- rendering or playing responses

### 5.2 Realtime Communication Layer
Responsible for:
- WebSocket connection management
- session lifecycle events
- event routing
- realtime message passing

### 5.3 Orchestration Layer
Responsible for:
- receiving transcript/audio events
- coordinating STT, LLM, and TTS services
- composing final output payloads
- managing flow of interaction

### 5.4 STT Layer
Responsible for:
- converting audio to text
- exposing a clean speech-to-text interface
- allowing different providers to be swapped in

### 5.5 LLM Layer
Responsible for:
- generating Vietnamese conversational responses
- consuming persona + memory + user input
- supporting future provider replacement

### 5.6 TTS Layer
Responsible for:
- converting response text into Vietnamese speech
- returning audio bytes, file path, or base64 data
- being replaceable by future voice models

### 5.7 Memory Layer
Responsible for:
- storing recent user and assistant messages
- retrieving recent context
- resetting or summarizing session memory

### 5.8 Persona Layer
Responsible for:
- defining character/personality behavior
- building system prompts
- keeping tone consistent

---

## 6. Phase 1 Scope

Phase 1 delivers an MVP with:
- FastAPI backend
- WebSocket endpoint
- mock or initial implementations of STT / LLM / TTS
- session management
- in-memory short-term memory
- persona system
- simple local test client

Phase 1 does NOT require:
- full streaming STT
- perfect low latency
- production infrastructure
- full long-term memory
- advanced tool use
- external platform integrations

---

## 7. Suggested Tech Stack

### Backend
- Python 3.11+
- FastAPI
- Uvicorn
- Pydantic
- websockets / built-in FastAPI WebSocket support

### AI Layer
- STT: faster-whisper (future)
- LLM: Hugging Face model or OpenAI-compatible endpoint
- TTS: XTTS or Vietnamese TTS provider (future)

### State / Storage
- in-memory store for phase 1
- Redis / database for future phases

### Testing
- pytest

---

## 8. Folder Structure

```text
project-root/
├─ app/
│  ├─ main.py
│  ├─ api/
│  │  ├─ routes/
│  │  │  ├─ health.py
│  │  │  ├─ config.py
│  │  │  └─ websocket.py
│  ├─ core/
│  │  ├─ config.py
│  │  ├─ logging.py
│  │  └─ constants.py
│  ├─ schemas/
│  │  ├─ message.py
│  │  ├─ websocket_events.py
│  │  ├─ session.py
│  │  └─ audio.py
│  ├─ services/
│  │  ├─ base/
│  │  │  ├─ stt_base.py
│  │  │  ├─ llm_base.py
│  │  │  └─ tts_base.py
│  │  ├─ mock/
│  │  │  ├─ mock_stt.py
│  │  │  ├─ mock_llm.py
│  │  │  └─ mock_tts.py
│  │  ├─ providers/
│  │  │  ├─ faster_whisper_stt.py
│  │  │  ├─ hf_llm.py
│  │  │  └─ xtts_tts.py
│  │  ├─ persona_service.py
│  │  ├─ memory_service.py
│  │  ├─ session_service.py
│  │  └─ service_factory.py
│  ├─ realtime/
│  │  ├─ orchestrator.py
│  │  ├─ connection_manager.py
│  │  └─ audio_buffer.py
│  ├─ persona/
│  │  └─ streamer_persona.txt
│  ├─ memory/
│  │  └─ store.py
│  └─ utils/
│     ├─ audio.py
│     ├─ ids.py
│     └─ encoding.py
├─ tests/
├─ .env.example
├─ requirements.txt
└─ README.md