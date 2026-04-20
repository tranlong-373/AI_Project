class AppError(Exception):
    status_code = 500
    code = "app_error"

    def __init__(self, message: str, *, code: str | None = None) -> None:
        super().__init__(message)
        self.message = message
        if code is not None:
            self.code = code


class SessionNotFoundError(AppError):
    status_code = 404
    code = "session_not_found"


class AudioBufferTooLargeError(AppError):
    status_code = 413
    code = "audio_buffer_too_large"


class EmptyAudioError(AppError):
    status_code = 400
    code = "empty_audio"


class ProviderConfigurationError(AppError):
    status_code = 503
    code = "provider_configuration_error"
