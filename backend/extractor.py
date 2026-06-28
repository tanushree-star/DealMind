import os
import json
from dotenv import load_dotenv
from .models import DealUpdate, Stakeholder, Commitment
from .prompts import EXTRACT_PROMPT
from .router import choose_model, estimate_cost, log_model_usage

load_dotenv()


def _create_groq_client():
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise RuntimeError("GROQ_API_KEY is required for transcript extraction.")
    from groq import Groq
    base_url = os.getenv("GROQ_BASE_URL")
    return Groq(api_key=api_key, base_url=base_url)


def _extract_json_block(text: str) -> str:
    start = text.find("{")
    end = text.rfind("}")
    if start == -1 or end == -1 or end <= start:
        raise ValueError("Model did not return valid JSON")
    return text[start : end + 1]


def test_connection():
    client = _create_groq_client()
    response = client.chat.completions.create(
        model=os.getenv("DEFAULT_PREMIUM_MODEL", "llama-3.3-70b-versatile"),
        messages=[
            {
                "role": "user",
                "content": "Reply with only: Hello from DealMind",
            }
        ],
        temperature=0,
    )
    return response.choices[0].message.content


async def extract_deal_update(deal_id: str, call_id: str, transcript: str) -> DealUpdate:
    model = choose_model("extract", confidence=0.9, remaining_budget=0.50)

    user_msg = f"""
deal_id: {deal_id}
call_id: {call_id}

Transcript:
{transcript}
"""

    client = _create_groq_client()
    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": EXTRACT_PROMPT},
            {"role": "user", "content": user_msg},
        ],
        temperature=0.2,
    )

    content = response.choices[0].message.content or ""
    data = json.loads(_extract_json_block(content))

    data["deal_id"] = deal_id
    data["call_id"] = call_id

    # Ensure expected keys exist and have safe defaults so Pydantic validation won't fail
    if not isinstance(data.get("summary"), str):
        data["summary"] = ""
    if not isinstance(data.get("objections"), list):
        data["objections"] = []
    if not isinstance(data.get("competitors"), list):
        data["competitors"] = []
    if not isinstance(data.get("personal_details"), list):
        data["personal_details"] = []
    if not isinstance(data.get("sentiment"), str):
        data["sentiment"] = ""
    # next_step can be null/None or a string
    if data.get("next_step") is None:
        data["next_step"] = None

    if isinstance(data.get("stakeholders"), list):
        data["stakeholders"] = [Stakeholder(**s).model_dump() for s in data["stakeholders"]]
    else:
        data["stakeholders"] = []

    if isinstance(data.get("commitments"), list):
        data["commitments"] = [Commitment(**c).model_dump() for c in data["commitments"]]
    else:
        data["commitments"] = []

    cost = estimate_cost("extract", model)
    log_model_usage(deal_id, "extract", model, cost, "cheap structured extraction")

    return DealUpdate(**data)