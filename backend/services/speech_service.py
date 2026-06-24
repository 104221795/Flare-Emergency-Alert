import asyncio
import os
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from openai import APIError, AuthenticationError, BadRequestError, OpenAI, RateLimitError

client = None


def _get_transcription_worker_count() -> int:
    try:
        value = int(os.getenv("OPENAI_TRANSCRIPTION_MAX_WORKERS", "4"))
    except ValueError:
        return 4

    return max(1, min(value, 8))


_TRANSCRIPTION_MAX_WORKERS = _get_transcription_worker_count()
_transcription_executor = ThreadPoolExecutor(
    max_workers=_TRANSCRIPTION_MAX_WORKERS,
    thread_name_prefix="voice-transcription",
)


class SpeechTranscriptionError(Exception):
    def __init__(self, message: str, status_code: int = 502):
        super().__init__(message)
        self.message = message
        self.status_code = status_code


def get_openai_client():
    global client

    api_key = os.getenv("OPENAI_API_KEY")

    if not api_key:
        raise SpeechTranscriptionError(
            "Voice transcription is not configured.",
            status_code=503,
        )

    if client is None:
        client = OpenAI(api_key=api_key)

    return client


def _extract_openai_error(exc: Exception) -> tuple[str, str | None]:
    body = getattr(exc, "body", None)

    if isinstance(body, dict):
        error = body.get("error")

        if isinstance(error, dict):
            return (
                error.get("message") or str(exc),
                error.get("code"),
            )

    return str(exc), None


def _transcribe_audio_file_sync(file_path: str, model: str, openai_client):
    with Path(file_path).open("rb") as audio_file:
        return openai_client.audio.transcriptions.create(
            model=model,
            file=audio_file,
        )


async def transcribe_audio_file(file_path: str) -> str:
    model = os.getenv("OPENAI_TRANSCRIPTION_MODEL", "whisper-1")

    try:
        openai_client = get_openai_client()
        loop = asyncio.get_running_loop()

        transcript = await loop.run_in_executor(
            _transcription_executor,
            _transcribe_audio_file_sync,
            file_path,
            model,
            openai_client,
        )

    except SpeechTranscriptionError:
        raise

    except BadRequestError as exc:
        message, code = _extract_openai_error(exc)
        normalized_message = message.lower()

        if (
            code == "audio_too_short"
            or "audio file is too short" in normalized_message
        ):
            raise SpeechTranscriptionError(
                "Audio file is too short. Hold the button and speak for at least one second.",
                status_code=422,
            ) from exc

        raise SpeechTranscriptionError(
            "Voice transcription could not read this audio. Please try again.",
            status_code=422,
        ) from exc

    except AuthenticationError as exc:
        raise SpeechTranscriptionError(
            "Voice transcription is not configured correctly.",
            status_code=503,
        ) from exc

    except RateLimitError as exc:
        raise SpeechTranscriptionError(
            "Voice transcription is temporarily rate limited. Please try again shortly.",
            status_code=429,
        ) from exc

    except APIError as exc:
        raise SpeechTranscriptionError(
            "Voice transcription service is temporarily unavailable.",
            status_code=502,
        ) from exc

    except Exception as exc:
        raise SpeechTranscriptionError(
            "Voice transcription failed. Please try again.",
            status_code=502,
        ) from exc

    return getattr(transcript, "text", "") or ""