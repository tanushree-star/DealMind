# DealMind

The B2B sales deal intelligence agent that never forgets an objection.

DealMind reads every call transcript for a deal, extracts objections, stakeholders, commitments, competitors, and personal context, then uses that memory to draft personalized follow-ups and call prep docs.

## Stack
- **Frontend:** Next.js + Tailwind
- **Backend:** FastAPI (Python)
- **Memory:** Hindsight-style `retain` / `recall` / `reflect`
- **Runtime intelligence:** Cascadeflow-style cheap-first routing + cost logging

## Run locally

### Backend
```bash
cd backend
python -m venv .venv
# Windows:
.venv\Scripts\activate
# Mac/Linux:
source .venv/bin/activate

pip install -r requirements.txt
uvicorn app:app --reload
