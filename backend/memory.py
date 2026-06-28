import json
from pathlib import Path
from typing import Dict

MEMORY_DIR = Path("storage/memories")
MEMORY_DIR.mkdir(parents=True, exist_ok=True)


def _memory_file(deal_id: str) -> Path:
    return MEMORY_DIR / f"{deal_id}.json"


def retain_call_memory(deal_id: str, memory_record: Dict):
    """Store a new call memory for a deal. (Hindsight retain equivalent.)"""
    path = _memory_file(deal_id)

    if path.exists():
        with open(path, "r") as f:
            data = json.load(f)
    else:
        data = {"deal_id": deal_id, "calls": []}

    data["calls"].append(memory_record)

    with open(path, "w") as f:
        json.dump(data, f, indent=2)


def recall_deal_context(deal_id: str) -> Dict:
    """Retrieve full deal memory. (Hindsight recall equivalent.)"""
    path = _memory_file(deal_id)
    if not path.exists():
        return {"deal_id": deal_id, "calls": []}

    with open(path, "r") as f:
        return json.load(f)


def reflect_on_deal(deal_id: str) -> Dict:
    """Consolidate memory across all calls. (Hindsight reflect equivalent.)"""
    data = recall_deal_context(deal_id)
    calls = data.get("calls", [])

    all_objections = []
    all_stakeholders = []
    all_competitors = []
    all_commitments = []
    all_personal = []

    for call in calls:
        all_objections.extend(call.get("objections", []))
        all_stakeholders.extend(call.get("stakeholders", []))
        all_competitors.extend(call.get("competitors", []))
        all_commitments.extend(call.get("commitments", []))
        all_personal.extend(call.get("personal_details", []))

    unique_objections = list(dict.fromkeys(all_objections))
    unique_competitors = list(dict.fromkeys(all_competitors))
    unique_personal = list(dict.fromkeys(all_personal))

    seen_names = set()
    deduped_stakeholders = []
    for s in all_stakeholders:
        if s.get("name") and s["name"] not in seen_names:
            seen_names.add(s["name"])
            deduped_stakeholders.append(s)

    return {
        "deal_id": deal_id,
        "num_calls": len(calls),
        "active_objections": unique_objections,
        "stakeholders": deduped_stakeholders,
        "competitors": unique_competitors,
        "commitments": all_commitments,
        "personal_details": unique_personal,
        "summary": f"{len(calls)} calls remembered. {len(unique_objections)} active objection themes.",
    }
