from pydantic import BaseModel
from typing import List, Optional


class Stakeholder(BaseModel):
    name: str
    role: Optional[str] = None
    sentiment: Optional[str] = None


class Commitment(BaseModel):
    owner: str
    action: str
    due_date: Optional[str] = None


class DealUpdate(BaseModel):
    deal_id: str
    call_id: str
    summary: str
    objections: List[str]
    stakeholders: List[Stakeholder]
    competitors: List[str]
    commitments: List[Commitment]
    personal_details: List[str]
    sentiment: str
    next_step: Optional[str] = None


class IngestRequest(BaseModel):
    deal_id: str
    call_id: str
    transcript: str


class FollowupRequest(BaseModel):
    deal_id: str
    recipient_name: str
    goal: str = "Draft a follow-up email"


class PrepRequest(BaseModel):
    deal_id: str
    goal: str = "Prep me for tomorrow's call"
