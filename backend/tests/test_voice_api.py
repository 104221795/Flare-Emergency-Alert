import os

import pytest
from fastapi.testclient import TestClient

from backend.api import voice as voice_api
from backend.api.main import app
from backend.services.speech_service import SpeechTranscriptionError


def test_voice_transcribe_returns_text_and_removes_temp_file(monkeypatch):
    captured = {}

    async def fake_transcribe(file_path):
        captured["file_path"] = file_path
        captured["exists_during_transcribe"] = os.path.exists(file_path)

        with open(file_path, "rb") as audio_file:
            captured["content"] = audio_file.read()

        return " School pickup is delayed. "

    monkeypatch.setattr(voice_api, "transcribe_audio_file", fake_transcribe)

    client = TestClient(app)
    response = client.post(
        "/api/voice/transcribe",
        files={"audio": ("voice.webm", b"fake-audio-bytes", "audio/webm")},
    )

    assert response.status_code == 200
    assert response.json() == {"text": "School pickup is delayed."}
    assert captured["exists_during_transcribe"] is True
    assert captured["content"] == b"fake-audio-bytes"
    assert os.path.exists(captured["file_path"]) is False


def test_voice_transcribe_rejects_empty_speech(monkeypatch):
    async def fake_transcribe(file_path):
        return "   "

    monkeypatch.setattr(voice_api, "transcribe_audio_file", fake_transcribe)

    client = TestClient(app)
    response = client.post(
        "/api/voice/transcribe",
        files={"audio": ("voice.webm", b"quiet-audio", "audio/webm")},
    )

    assert response.status_code == 422
    assert response.json()["detail"] == (
        "No speech detected. Hold the button and speak clearly."
    )

def test_voice_transcribe_returns_transcription_errors_to_client(monkeypatch):
    async def fake_transcribe(file_path):
        raise SpeechTranscriptionError(
            "Audio file is too short. Hold the button and speak for at least one second.",
            status_code=422,
        )

    monkeypatch.setattr(voice_api, "transcribe_audio_file", fake_transcribe)

    client = TestClient(app)
    response = client.post(
        "/api/voice/transcribe",
        files={"audio": ("voice.webm", b"tiny-audio", "audio/webm")},
    )

    assert response.status_code == 422
    assert response.json()["detail"] == (
        "Audio file is too short. Hold the button and speak for at least one second."
    )


def test_voice_transcribe_rejects_oversized_upload(monkeypatch):
    async def fail_if_called(file_path):
        raise AssertionError("Oversized audio should not be transcribed")

    monkeypatch.setattr(voice_api, "MAX_AUDIO_BYTES", 8)
    monkeypatch.setattr(voice_api, "transcribe_audio_file", fail_if_called)

    client = TestClient(app)
    response = client.post(
        "/api/voice/transcribe",
        files={"audio": ("voice.webm", b"audio-over-limit", "audio/webm")},
    )

    assert response.status_code == 413
    assert response.json()["detail"] == "Audio file is too large."

def test_voice_transcribe_rejects_empty_upload(monkeypatch):
    async def fail_if_called(file_path):
        raise AssertionError("Empty audio should not be transcribed")

    monkeypatch.setattr(voice_api, "transcribe_audio_file", fail_if_called)

    client = TestClient(app)
    response = client.post(
        "/api/voice/transcribe",
        files={"audio": ("voice.webm", b"", "audio/webm")},
    )

    assert response.status_code == 422
    assert response.json()["detail"] == "No audio detected."


@pytest.mark.anyio
async def test_voice_transcribe_closes_upload_and_cleans_temp_file(monkeypatch):
    removed_paths = []
    closed = {"called": False}

    class FakeUpload:
        filename = "voice.webm"

        def __init__(self):
            self._chunks = [b"voice-bytes", b""]

        async def read(self, size):
            return self._chunks.pop(0)

        async def close(self):
            closed["called"] = True

    async def fake_transcribe(file_path):
        assert os.path.exists(file_path)
        return "All clear"

    original_remove = voice_api.os.remove

    def capture_remove(file_path):
        removed_paths.append(file_path)
        original_remove(file_path)

    monkeypatch.setattr(voice_api, "transcribe_audio_file", fake_transcribe)
    monkeypatch.setattr(voice_api.os, "remove", capture_remove)

    result = await voice_api.transcribe_voice(FakeUpload())

    assert result == {"text": "All clear"}
    assert closed["called"] is True
    assert len(removed_paths) == 1
    assert os.path.exists(removed_paths[0]) is False
