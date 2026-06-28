import os
import tempfile
import logging
from pathlib import Path
from dotenv import load_dotenv
from pathlib import Path
from fastapi import UploadFile, HTTPException
import httpx

load_dotenv()

logger = logging.getLogger("dealmind.transcribe")

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OPENAI_TRANSCRIBE_MODEL = os.getenv("OPENAI_TRANSCRIBE_MODEL", "whisper-1")
GROQ_TRANSCRIBE_MODEL = os.getenv("GROQ_TRANSCRIBE_MODEL", "whisper-1")
GROQ_BASE_URL = os.getenv("GROQ_BASE_URL", "https://api.groq.ai")
OPENAI_TRANSCRIBE_URL = os.getenv("OPENAI_TRANSCRIBE_URL", "https://api.openai.com/v1/audio/transcriptions")


async def transcribe_audio(audio_file: UploadFile) -> dict:
    logger.info("Audio received for transcription")
    if not (GROQ_API_KEY or OPENAI_API_KEY):
        if TRANSCRIBE_LOCAL_FALLBACK:
            sample = _load_sample_transcript()
            if sample:
                logger.info("No providers configured — returning sample transcript")
                return {"transcript": sample}
        logger.error("No transcription provider configured")
        raise HTTPException(status_code=500, detail={"error": "No transcription provider configured."})

    content = await audio_file.read()
    audio_size = len(content)
    logger.info(f"Audio size: {audio_size} bytes")

    # Immediate demo-mode short-circuit: return sample transcript when enabled
    if TRANSCRIBE_LOCAL_FALLBACK:
        sample = _load_sample_transcript()
        if sample:
            logger.info("TRANSCRIBE_LOCAL_FALLBACK is enabled — returning sample transcript")
            return {"transcript": sample}

    suffix = Path(audio_file.filename or "recording.webm").suffix or ".webm"
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as temp_file:
        temp_path = Path(temp_file.name)
        temp_file.write(content)

    try:
        transcript = None

        if GROQ_API_KEY:
            logger.info("Transcription started using Groq Whisper API")
            try:
                transcript = await _transcribe_with_groq(temp_path, audio_file.filename or "recording.webm")
            except HTTPException:
                raise
            except Exception as groq_exc:
                logger.warning("Groq transcription failed, attempting fallback: %s", groq_exc)
                if OPENAI_API_KEY:
                    logger.info("Falling back to OpenAI Whisper API")
                    transcript = await _transcribe_with_openai(temp_path, audio_file.filename or "recording.webm")
                else:
                    raise HTTPException(
                        status_code=502,
                        detail={
                            "error": f"Groq transcription failed: {groq_exc}. Check GROQ_API_KEY, GROQ_BASE_URL, and network access."
                        },
                    )

        if transcript is None:
            logger.info("Transcription started using OpenAI Whisper API")
            transcript = await _transcribe_with_openai(temp_path, audio_file.filename or "recording.webm")

        logger.info("Transcription completed")
        return {"transcript": transcript}
    except HTTPException:
        raise
    except Exception as exc:
        logger.exception("Transcription failed")
        raise HTTPException(status_code=500, detail={"error": str(exc)})
    finally:
        try:
            temp_path.unlink()
            logger.info(f"Temporary audio file deleted: {temp_path}")
        except Exception as cleanup_exc:
            logger.warning(f"Failed to delete temporary audio file: {cleanup_exc}")


async def _transcribe_with_groq(file_path: Path, filename: str) -> str:
    if not GROQ_API_KEY:
        raise HTTPException(status_code=500, detail={"error": "Groq API key not configured."})

    from groq import Groq

    client = Groq(api_key=GROQ_API_KEY, base_url=GROQ_BASE_URL)
    with open(file_path, "rb") as audio_stream:
        response = client.audio.transcriptions.create(
            model=GROQ_TRANSCRIBE_MODEL,
            file=(filename, audio_stream, "application/octet-stream"),
        )

    payload = response if isinstance(response, dict) else getattr(response, "data", {})
    transcript = (
        payload.get("text")
        or payload.get("transcript")
        or (payload.get("choices") and payload["choices"][0].get("text"))
        or ""
    )
    if not transcript:
        raise ValueError("Groq transcription response did not include text.")
    return transcript


async def _transcribe_with_openai(file_path: Path, filename: str) -> str:
    if not OPENAI_API_KEY:
        raise HTTPException(status_code=500, detail={"error": "OpenAI API key not configured."})

    with open(file_path, "rb") as audio_stream:
        files = {
            "file": (filename, audio_stream, "application/octet-stream"),
        }
        data = {"model": OPENAI_TRANSCRIBE_MODEL}
        headers = {"Authorization": f"Bearer {OPENAI_API_KEY}"}

        async with httpx.AsyncClient(timeout=120.0) as client:
            response = await client.post(OPENAI_TRANSCRIBE_URL, headers=headers, data=data, files=files)
            response.raise_for_status()
            payload = response.json()

    transcript = payload.get("text") or payload.get("transcript") or ""
    if not transcript:
        raise ValueError("OpenAI transcription response did not include text.")
    return transcript