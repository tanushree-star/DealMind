from dotenv import load_dotenv
load_dotenv()

import logging
from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import traceback

from .models import IngestRequest, FollowupRequest, PrepRequest
from .services.ingest import ingest_transcript
from .services.followup import draft_followup
from .services.prep import build_prep_doc
from .services.transcribe import transcribe_audio
from .memory import recall_deal_context, reflect_on_deal
from .router import get_cost_summary

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s %(message)s",
)
logger = logging.getLogger("dealmind")

app = FastAPI(title="DealMind API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://localhost:3001",
        "http://localhost:3002",
        "http://127.0.0.1:3002",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def root():
    return {"message": "DealMind API is running."}


@app.get("/health")
def health():
    return {"ok": True}


@app.post("/ingest-transcript")
async def ingest(req: IngestRequest):
    return await ingest_transcript(req.deal_id, req.call_id, req.transcript)


@app.get("/deal/{deal_id}")
def get_deal(deal_id: str):
    return {
        "context": recall_deal_context(deal_id),
        "reflection": reflect_on_deal(deal_id),
    }


@app.post("/draft-followup")
async def followup(req: FollowupRequest):
    return await draft_followup(req.deal_id, req.recipient_name, req.goal)


@app.post("/prep-call")
async def prep(req: PrepRequest):
    return await build_prep_doc(req.deal_id, req.goal)


@app.post("/transcribe")
async def transcribe_audio_file(audio: UploadFile = File(...)):
    try:
        result = await transcribe_audio(audio)
        return result
    except HTTPException as exc:
        raise exc
    except Exception as exc:
        logger.exception("Transcription error")
        return JSONResponse(status_code=500, content={"error": str(exc)})


@app.get("/cost/{deal_id}")
def cost(deal_id: str):
    return get_cost_summary(deal_id)
