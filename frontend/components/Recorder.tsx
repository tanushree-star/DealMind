"use client";

import { useEffect, useMemo, useState } from "react";
import { transcribeAudio } from "../services/api";

interface RecorderProps {
  onTranscript: (transcript: string) => void;
  onStatus: (status: string) => void;
}

export default function Recorder({ onTranscript, onStatus }: RecorderProps) {
  const [isRecording, setIsRecording] = useState(false);
  const [recorder, setRecorder] = useState<MediaRecorder | null>(null);
  const [timer, setTimer] = useState(0);
  const [isUploading, setIsUploading] = useState(false);
  const [error, setError] = useState("");

  const recordingTime = useMemo(() => {
    const minutes = Math.floor(timer / 60);
    const seconds = timer % 60;
    return `${minutes.toString().padStart(2, "0")}:${seconds.toString().padStart(2, "0")}`;
  }, [timer]);

  useEffect(() => {
    let interval: number | null = null;
    if (isRecording) {
      interval = window.setInterval(() => setTimer((prev) => prev + 1), 1000);
    }
    return () => {
      if (interval !== null) window.clearInterval(interval);
    };
  }, [isRecording]);

  useEffect(() => {
    if (isRecording) {
      onStatus(`Recording… ${recordingTime}`);
    }
  }, [isRecording, recordingTime, onStatus]);

  async function startRecording() {
    setError("");
    if (!navigator.mediaDevices?.getUserMedia) {
      setError("Microphone access is not supported in this browser.");
      return;
    }

    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      const mediaRecorder = new MediaRecorder(stream);
      const chunks: Blob[] = [];

      mediaRecorder.ondataavailable = (event) => {
        if (event.data.size > 0) {
          chunks.push(event.data);
        }
      };

      mediaRecorder.onstop = () => {
        const audioBlob = new Blob(chunks, { type: "audio/webm" });
        setIsUploading(true);
        setIsRecording(false);
        onStatus("Uploading audio for transcription...");
        uploadAudio(audioBlob);
      };

      mediaRecorder.start();
      setRecorder(mediaRecorder);
      setTimer(0);
      setIsRecording(true);
      onStatus("Recording started");
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : "Microphone permission denied or unavailable.");
      onStatus("");
    }
  }

  function stopRecording() {
    if (!recorder) return;
    recorder.stop();
    recorder.stream.getTracks().forEach((track) => track.stop());
    setRecorder(null);
    setIsRecording(false);
  }

  async function uploadAudio(blob: Blob) {
    const formData = new FormData();
    formData.append("audio", blob, "recording.webm");

    try {
      const result = await transcribeAudio(formData);
      onTranscript(result.transcript);
      onStatus("Transcription complete");
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : "Transcription failed.");
      onStatus("Transcription failed");
    } finally {
      setIsUploading(false);
    }
  }

  return (
    <div className="mb-6 p-4 rounded-2xl bg-white shadow">
      <div className="flex flex-col gap-3">
        <div className="flex flex-wrap items-center gap-3">
          <div className="text-lg font-semibold">🎙️ Call Recorder</div>
          {isRecording && (
            <span className="flex items-center gap-2 text-red-600 text-sm">
              <span className="h-2.5 w-2.5 rounded-full bg-red-600 animate-pulse" />
              Recording
            </span>
          )}
        </div>

        <div className="flex flex-wrap gap-2">
          <button
            type="button"
            onClick={startRecording}
            disabled={isRecording || isUploading}
            className="bg-blue-600 hover:bg-blue-700 disabled:bg-slate-300 disabled:cursor-not-allowed text-white px-4 py-2 rounded"
          >
            Start Recording
          </button>
          <button
            type="button"
            onClick={stopRecording}
            disabled={!isRecording || isUploading}
            className="bg-rose-600 hover:bg-rose-700 disabled:bg-slate-300 disabled:cursor-not-allowed text-white px-4 py-2 rounded"
          >
            Stop Recording
          </button>
          <div className="px-3 py-2 rounded bg-slate-100 text-sm text-slate-700">
            {isUploading
              ? "Uploading…"
              : isRecording
              ? `Live: ${recordingTime}`
              : "Idle"}
          </div>
        </div>

        {isUploading && <div className="text-sm text-slate-600">Uploading and transcribing audio…</div>}
        {error && <div className="text-sm text-rose-700">{error}</div>}
      </div>
    </div>
  );
}
