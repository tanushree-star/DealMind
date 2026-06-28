import os
import json
from datetime import datetime
from pathlib import Path

LOG_DIR = Path("storage/logs")
LOG_DIR.mkdir(parents=True, exist_ok=True)

CHEAP_MODEL = os.getenv("DEFAULT_CHEAP_MODEL", "gpt-4o-mini")
PREMIUM_MODEL = os.getenv("DEFAULT_PREMIUM_MODEL", "gpt-4o")


def choose_model(task_type: str, confidence: float = 0.8, remaining_budget: float = 0.50) -> str:
    """Cheap-first routing with selective escalation."""
    if task_type in ["extract", "cleanup"]:
        return CHEAP_MODEL

    if task_type == "reflect":
        return CHEAP_MODEL

    if task_type == "followup_email":
        # Escalate to premium model when tone matters AND budget allows
        if confidence < 0.7 and remaining_budget > 0.10:
            return PREMIUM_MODEL
        return CHEAP_MODEL

    if task_type == "prep_doc":
        if remaining_budget > 0.10:
            return PREMIUM_MODEL
        return CHEAP_MODEL

    return CHEAP_MODEL


def estimate_cost(task_type: str, model: str) -> float:
    """Rough USD cost estimates per call."""
    if model == PREMIUM_MODEL:
        premium_costs = {
            "extract": 0.01,
            "reflect": 0.015,
            "followup_email": 0.04,
            "prep_doc": 0.05,
        }
        return premium_costs.get(task_type, 0.01)

    cheap_costs = {
        "extract": 0.002,
        "reflect": 0.003,
        "followup_email": 0.018,
        "prep_doc": 0.02,
    }
    return cheap_costs.get(task_type, 0.002)


def log_model_usage(deal_id: str, task_type: str, model: str, cost: float, reason: str):
    """Append a routing decision to per-deal cost log."""
    log_file = LOG_DIR / f"{deal_id}.jsonl"
    row = {
        "timestamp": datetime.utcnow().isoformat(),
        "deal_id": deal_id,
        "task_type": task_type,
        "model": model,
        "estimated_cost_usd": cost,
        "reason": reason,
    }
    with open(log_file, "a") as f:
        f.write(json.dumps(row) + "\n")


def get_cost_summary(deal_id: str) -> dict:
    """Return total cost + per-task breakdown for one deal."""
    log_file = LOG_DIR / f"{deal_id}.jsonl"
    if not log_file.exists():
        return {"deal_id": deal_id, "total_cost_usd": 0.0, "events": []}

    events = []
    total = 0.0
    with open(log_file, "r") as f:
        for line in f:
            row = json.loads(line)
            events.append(row)
            total += row.get("estimated_cost_usd", 0.0)

    return {
        "deal_id": deal_id,
        "total_cost_usd": round(total, 4),
        "events": events,
    }
