import os
from dotenv import load_dotenv
from ..prompts import PREP_PROMPT
from ..memory import recall_deal_context, reflect_on_deal
from ..router import choose_model, estimate_cost, log_model_usage

load_dotenv()


def _create_groq_client():
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise RuntimeError("GROQ_API_KEY is required for prep generation.")
    from groq import Groq
    base_url = os.getenv("GROQ_BASE_URL")
    return Groq(api_key=api_key, base_url=base_url)


async def build_prep_doc(deal_id: str, goal: str):
    context = recall_deal_context(deal_id)
    reflection = reflect_on_deal(deal_id)

    model = choose_model("prep_doc", confidence=0.7, remaining_budget=0.50)

    user_msg = f"""
Goal: {goal}

Deal context:
{context}

Reflection:
{reflection}
"""

    client = _create_groq_client()
    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": PREP_PROMPT},
            {"role": "user", "content": user_msg},
        ],
        temperature=0.4,
    )

    result = response.choices[0].message.content

    cost = estimate_cost("prep_doc", model)
    log_model_usage(deal_id, "prep_doc", model, cost, "call preparation")

    return {
        "deal_id": deal_id,
        "model_used": model,
        "estimated_cost_usd": cost,
        "prep_doc": result,
    }