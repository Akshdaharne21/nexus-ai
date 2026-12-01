import json
import logging

import anthropic

from app.config import settings
from app.schemas import TriageResult

log = logging.getLogger(__name__)

SYSTEM_PROMPT = """You are a support-ticket triage engine for a SaaS company.
Analyze the ticket and respond with ONLY a JSON object, no prose, no markdown fences:
{
  "category": "billing" | "technical" | "account" | "feature_request" | "other",
  "priority": "low" | "medium" | "high" | "urgent",
  "sentiment": "positive" | "neutral" | "negative" | "angry",
  "summary": "<one sentence, max 25 words>"
}
Use "urgent" only for outages, data loss, security issues, or payment failures blocking the customer."""

_client = anthropic.Anthropic(api_key=settings.anthropic_api_key)

FALLBACK = TriageResult(
    category="other", priority="medium", sentiment="neutral",
    summary="Automatic triage unavailable; needs manual review.",
)


def triage_ticket(subject: str, body: str) -> TriageResult:
    """Classify a ticket. Never raises: falls back to a safe default so ticket creation never breaks."""
    try:
        response = _client.messages.create(
            model=settings.llm_model,
            max_tokens=300,
            system=SYSTEM_PROMPT,
            messages=[{"role": "user", "content": f"Subject: {subject}\n\nBody:\n{body}"}],
        )
        text = response.content[0].text.strip()
        text = text.removeprefix("```json").removesuffix("```").strip()
        return TriageResult.model_validate(json.loads(text))
    except Exception:
        log.exception("Triage failed; using fallback")
        return FALLBACK
