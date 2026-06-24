import os
import tempfile
from pathlib import Path

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile

from backend.models.admin import Admin
from backend.services.auth_service import require_operator_or_admin_dep
from backend.services.speech_service import (
    SpeechTranscriptionError,
    transcribe_audio_file,
)

router = APIRouter(prefix="/api/voice", tags=["voice"])

MAX_AUDIO_BYTES = 10 * 1024 * 1024

@router.post("/transcribe")
async def transcribe_voice(
    audio: UploadFile = File(...),
    current_user: Admin = Depends(require_operator_or_admin_dep),
):
    suffix = Path(audio.filename or "voice.webm").suffix or ".webm"
    total_size = 0
    temp_path = None

    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as temp_file:
            temp_path = temp_file.name

            while chunk := await audio.read(1024 * 1024):
                total_size += len(chunk)

                if total_size > MAX_AUDIO_BYTES:
                    raise HTTPException(
                        status_code=413,
                        detail="Audio file is too large.",
                    )

                temp_file.write(chunk)

        if total_size == 0:
            raise HTTPException(
                status_code=422,
                detail="No audio detected.",
            )

        try:
            text = (await transcribe_audio_file(temp_path)).strip()

        except SpeechTranscriptionError as exc:
            raise HTTPException(
                status_code=exc.status_code,
                detail=exc.message,
            ) from exc

        if not text:
            raise HTTPException(
                status_code=422,
                detail="No speech detected. Hold the button and speak clearly.",
            )

        return {"text": text}

    finally:
        await audio.close()

        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)