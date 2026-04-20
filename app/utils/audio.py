import base64


def encode_audio_base64(audio_bytes: bytes) -> str:
    return base64.b64encode(audio_bytes).decode("ascii")


def decode_audio_base64(audio_base64: str) -> bytes:
    return base64.b64decode(audio_base64.encode("ascii"), validate=True)


def audio_data_url(audio_bytes: bytes, mime_type: str) -> str:
    return f"data:{mime_type};base64,{encode_audio_base64(audio_bytes)}"
