from ..extractor import extract_deal_update
from ..memory import retain_call_memory, reflect_on_deal


async def ingest_transcript(deal_id: str, call_id: str, transcript: str):
    update = await extract_deal_update(deal_id, call_id, transcript)

    memory_record = {
        "call_id": update.call_id,
        "summary": update.summary,
        "objections": update.objections,
        "stakeholders": [s.model_dump() for s in update.stakeholders],
        "competitors": update.competitors,
        "commitments": [c.model_dump() for c in update.commitments],
        "personal_details": update.personal_details,
        "sentiment": update.sentiment,
        "next_step": update.next_step,
    }

    retain_call_memory(deal_id, memory_record)
    reflection = reflect_on_deal(deal_id)

    return {
        "ingested": True,
        "deal_update": update.model_dump(),
        "reflection": reflection,
    }

