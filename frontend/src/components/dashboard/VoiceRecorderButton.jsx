"use client";

import { Loader2, Mic, MicOff } from "lucide-react";
import { useEffect, useRef, useState } from "react";
const MIN_RECORDING_MS = 300;

export default function VoiceRecorderButton({
  onTranscript,
  onInterimTranscript,
  onRecordingStart,
  disabled = false,
}) {
  const recorderRef = useRef(null);
  const recognitionRef = useRef(null);
  const streamRef = useRef(null);
  const chunksRef = useRef([]);
  const finalSpeechRef = useRef("");
  const pointerIdRef = useRef(null);
  const recordingStartedAtRef = useRef(null);
  const stopRequestedRef = useRef(false);
  const liveTranscriptRef = useRef("");
  const onInterimTranscriptRef = useRef(onInterimTranscript);
  const onRecordingStartRef = useRef(onRecordingStart);

  const [recording, setRecording] = useState(false);
  const [transcribing, setTranscribing] = useState(false);
  const [error, setError] = useState("");
  const [liveTranscript, setLiveTranscript] = useState("");
  const [liveRecognitionAvailable, setLiveRecognitionAvailable] = useState(false);
  const [liveRecognitionActive, setLiveRecognitionActive] = useState(false);
  const [recordingSeconds, setRecordingSeconds] = useState(0);

  useEffect(() => {
    onInterimTranscriptRef.current = onInterimTranscript;
    onRecordingStartRef.current = onRecordingStart;
  }, [onInterimTranscript, onRecordingStart]);

  useEffect(() => {
    if (typeof window === "undefined") return;

    setLiveRecognitionAvailable(
      Boolean(window.SpeechRecognition || window.webkitSpeechRecognition)
    );
  }, []);

  useEffect(() => {
    if (!recording) {
      return undefined;
    }

    const updateTimer = () => {
      const startedAt = recordingStartedAtRef.current || Date.now();
      setRecordingSeconds(Math.max(0, Math.floor((Date.now() - startedAt) / 1000)));
    };

    updateTimer();
    const intervalId = window.setInterval(updateTimer, 250);

    return () => window.clearInterval(intervalId);
  }, [recording]);

  const stopTracks = () => {
    streamRef.current?.getTracks?.().forEach((track) => track.stop());
    streamRef.current = null;
  };

  const getRecorderOptions = () => {
    if (typeof MediaRecorder === "undefined") {
      return null;
    }

    const supportedType = [
      "audio/webm;codecs=opus",
      "audio/webm",
      "audio/mp4",
    ].find((type) => MediaRecorder.isTypeSupported(type));

    return supportedType ? { mimeType: supportedType } : {};
  };

  const startLiveRecognition = () => {
    if (typeof window === "undefined") return false;

    const Recognition =
      window.SpeechRecognition || window.webkitSpeechRecognition;

    if (!Recognition) {
      setLiveRecognitionActive(false);
      return false;
    }

    const recognition = new Recognition();
    recognition.continuous = true;
    recognition.interimResults = true;
    recognition.lang = "en-US";

    recognition.onresult = (event) => {
      let interim = "";

      for (let index = event.resultIndex; index < event.results.length; index += 1) {
        const result = event.results[index];
        const text = result?.[0]?.transcript || "";

        if (result.isFinal) {
          finalSpeechRef.current = `${finalSpeechRef.current} ${text}`.trim();
        } else {
          interim = `${interim} ${text}`.trim();
        }
      }

      const combinedTranscript = `${finalSpeechRef.current} ${interim}`.trim();
      liveTranscriptRef.current = combinedTranscript;
      setLiveTranscript(combinedTranscript);
      onInterimTranscriptRef.current?.(combinedTranscript);
    };

    recognition.onerror = () => {
      setLiveRecognitionActive(false);
      recognitionRef.current = null;
    };

    recognition.onend = () => {
      if (recordingStartedAtRef.current && !stopRequestedRef.current) {
        try {
          recognition.start();
          setLiveRecognitionActive(true);
        } catch {
          setLiveRecognitionActive(false);
          recognitionRef.current = null;
        }
      }
    };

    recognitionRef.current = recognition;

    try {
      recognition.start();
      setLiveRecognitionActive(true);
      return true;
    } catch {
      setLiveRecognitionActive(false);
      recognitionRef.current = null;
      return false;
    }
  };

  const stopLiveRecognition = () => {
    stopRequestedRef.current = true;

    if (!recognitionRef.current) return;

    try {
      recognitionRef.current.stop();
    } catch {
      recognitionRef.current.abort?.();
    }

    setLiveRecognitionActive(false);
    recognitionRef.current = null;
  };

  const startRecording = async () => {
    if (disabled || recording || transcribing) return;

    setError("");
    setLiveTranscript("");
    liveTranscriptRef.current = "";
    setLiveRecognitionActive(false);
    setRecordingSeconds(0);
    chunksRef.current = [];
    finalSpeechRef.current = "";
    stopRequestedRef.current = false;
    onRecordingStartRef.current?.();

    try {
      if (!navigator.mediaDevices?.getUserMedia || typeof MediaRecorder === "undefined") {
        setError("Voice recording is not supported in this browser.");
        return;
      }

      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      streamRef.current = stream;

      const recorderOptions = getRecorderOptions();
      const recorder = recorderOptions
        ? new MediaRecorder(stream, recorderOptions)
        : new MediaRecorder(stream);

      recorderRef.current = recorder;

      recorder.ondataavailable = (event) => {
        if (event.data?.size > 0) chunksRef.current.push(event.data);
      };

      recorder.onstop = async () => {
        const recordedForMs = recordingStartedAtRef.current
          ? Date.now() - recordingStartedAtRef.current
          : 0;

        setRecording(false);
        recordingStartedAtRef.current = null;
        stopLiveRecognition();
        stopTracks();

        if (recordedForMs < MIN_RECORDING_MS) {
          setError(
            "Audio is too short. Hold the button and speak for at least one second."
          );
          return;
        }

        const audioBlob = new Blob(chunksRef.current, {
          type: recorder.mimeType || chunksRef.current[0]?.type || "audio/webm",
        });

        if (!audioBlob.size) {
          setError("No audio detected.");
          return;
        }

        setTranscribing(true);

        try {
          const { api } = await import("@/lib/api");
          const data = await api.transcribeVoice(audioBlob);

          if (!data?.text) {
            const browserTranscript = liveTranscriptRef.current.trim();

            if (browserTranscript) {
              onTranscript(browserTranscript);
              return;
            }

            setError("No speech detected. Hold the button and speak clearly.");
            return;
          }

          onTranscript(data.text.trim());
        } catch (err) {
          const browserTranscript = liveTranscriptRef.current.trim();

          if (browserTranscript) {
            onTranscript(browserTranscript);
            setError("Used live transcript because server transcription failed.");
            return;
          }

          const message = err?.message || "Voice transcription failed.";

          setError(
            message === "Failed to fetch"
              ? "Voice transcription service is unavailable. Please try again or type the details manually."
              : message
          );
        } finally {
          setTranscribing(false);
        }
      };

      recorder.start(500);
      recordingStartedAtRef.current = Date.now();
      startLiveRecognition();
      setRecording(true);
    } catch {
      setError("Microphone permission denied or unavailable.");
      recordingStartedAtRef.current = null;
      stopLiveRecognition();
      stopTracks();
    }
  };

  const stopRecording = () => {
    stopRequestedRef.current = true;

    if (recorderRef.current && recorderRef.current.state !== "inactive") {
      recorderRef.current.requestData?.();
      recorderRef.current.stop();
      return;
    }

    stopLiveRecognition();
    stopTracks();
  };

  const handlePointerDown = (event) => {
    if (event.button !== undefined && event.button !== 0) return;

    pointerIdRef.current = event.pointerId;
    event.currentTarget.setPointerCapture?.(event.pointerId);
    startRecording();
  };

  const handlePointerUp = (event) => {
    if (pointerIdRef.current !== event.pointerId) return;

    pointerIdRef.current = null;
    event.currentTarget.releasePointerCapture?.(event.pointerId);
    stopRecording();
  };

  const handleKeyDown = (event) => {
    if (event.repeat || (event.key !== " " && event.key !== "Enter")) return;

    event.preventDefault();
    startRecording();
  };

  const handleKeyUp = (event) => {
    if (event.key !== " " && event.key !== "Enter") return;

    event.preventDefault();
    stopRecording();
  };

  const statusText = recording
    ? liveRecognitionActive
      ? "Listening... Your words will appear in Details."
      : "Recording. Live transcription is not available in this browser."
    : transcribing
    ? "Finalizing transcript..."
    : liveRecognitionAvailable
    ? "Hold the mic and speak. Your words will appear in Details while you talk."
    : "Hold the mic and speak.";

  return (
    <div className="mt-3 rounded-xl border border-slate-800 bg-slate-950/70 p-3">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center">
        <button
          type="button"
          disabled={disabled || transcribing}
          aria-pressed={recording}
          onPointerDown={handlePointerDown}
          onPointerUp={handlePointerUp}
          onPointerCancel={handlePointerUp}
          onLostPointerCapture={() => recording && stopRecording()}
          onKeyDown={handleKeyDown}
          onKeyUp={handleKeyUp}
          className={`inline-flex min-h-12 w-full touch-none select-none items-center justify-center gap-2 rounded-xl border px-4 py-3 text-sm font-semibold transition focus:outline-none focus:ring-2 focus:ring-red-400 focus:ring-offset-2 focus:ring-offset-slate-950 sm:w-auto ${
            recording
              ? "border-red-400 bg-red-600 text-white shadow-lg shadow-red-950/40"
              : "border-slate-700 bg-slate-900 text-slate-100 hover:border-slate-500 hover:bg-slate-800"
          } disabled:opacity-60`}
        >
          {recording ? (
            <MicOff className="h-4 w-4" aria-hidden="true" />
          ) : transcribing ? (
            <Loader2 className="h-4 w-4 animate-spin" aria-hidden="true" />
          ) : (
            <Mic className="h-4 w-4" aria-hidden="true" />
          )}
          {recording
            ? `Release to transcribe${recordingSeconds ? ` (${recordingSeconds}s)` : ""}`
            : transcribing
            ? "Transcribing"
            : "Hold to Talk"}
        </button>

        <p
          className={`min-h-5 text-sm ${
            recording ? "text-red-100" : "text-slate-400"
          }`}
          aria-live="polite"
        >
          {statusText}
        </p>
      </div>

      {error && <p className="mt-3 text-xs text-amber-300">{error}</p>}
    </div>
  );
}
