import os
from dotenv import load_dotenv
from ..prompts import FOLLOWUP_PROMPT
from ..memory import recall_deal_context, reflect_on_deal
from ..router import choose_model, estimate_cost, log_model_usage

load_dotenv()

CHEAP_MODEL = os.getenv("DEFAULT_CHEAP_MODEL", "llama-3.1-8b-instant")


def _create_groq_client():
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise RuntimeError("GROQ_API_KEY is required for followup generation.")
    from groq import Groq
    base_url = os.getenv("GROQ_BASE_URL")
    return Groq(api_key=api_key, base_url=base_url) 


async def draft_followup(deal_id: str, recipient_name: str, goal: str):
    context = recall_deal_context(deal_id)
    reflection = reflect_on_deal(deal_id)

    confidence = 0.65 if reflection["num_calls"] >= 2 else 0.85
    model = choose_model("followup_email", confidence=confidence, remaining_budget=0.50)

    user_msg = f"""
Recipient: {recipient_name}
Goal: {goal}

Full deal context:
{context}

Reflection summary:
{reflection}
"""

    client = _create_groq_client()
    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": FOLLOWUP_PROMPT},
            {"role": "user", "content": user_msg},
        ],
        temperature=0.5,
    )

    email_text = response.choices[0].message.content

    cost = estimate_cost("followup_email", model)
    reason = (
        "escalated to premium for tone"
        if model != CHEAP_MODEL
        else "cheap model sufficient"
    )
    log_model_usage(deal_id, "followup_email", model, cost, reason)

    return {
        "deal_id": deal_id,
        "recipient_name": recipient_name,
        "model_used": model,
        "estimated_cost_usd": cost,
        "email": email_text,
        "reflection": reflection,
    }