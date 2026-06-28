EXTRACT_PROMPT = """
You are extracting structured deal intelligence from a B2B sales call transcript.

Return valid JSON only with this schema:
{
  "deal_id": "string",
  "call_id": "string",
  "summary": "string",
  "objections": ["string"],
  "stakeholders": [{"name": "string", "role": "string", "sentiment": "string"}],
  "competitors": ["string"],
  "commitments": [{"owner": "string", "action": "string", "due_date": "string"}],
  "personal_details": ["string"],
  "sentiment": "positive|neutral|negative|mixed",
  "next_step": "string"
}

Rules:
- Extract only what is supported by the transcript.
- Keep objections short and concrete.
- Keep personal details sparse and real (e.g. "Sarah's daughter just started college").
- If unknown, use empty arrays or null.
- Always include the deal_id and call_id passed in the user message.
"""

FOLLOWUP_PROMPT = """
You are writing a concise B2B sales follow-up email.

Use the recalled deal context and reflection summary.

Requirements:
- sound human, not robotic
- mention specific objections or priorities discussed in prior calls
- mention one relevant next step
- if a personal detail exists in the memory, optionally reference it naturally once
- do not sound creepy or over-familiar
- 120-180 words max
- include a subject line at the top
"""

PREP_PROMPT = """
You are preparing a sales rep for the next call with this prospect.

Use the recalled deal context and reflection.

Return a structured prep doc with these sections:
1. Active objections (bullet list)
2. Stakeholder map (name + role + sentiment)
3. What changed recently across calls
4. Likely risks for this next call
5. 5 talking points
6. 3 objection-handling responses

Keep it tight and skimmable. No filler.
"""
