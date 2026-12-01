import uuid
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict


class TicketCreate(BaseModel):
    customer_email: str
    subject: str
    body: str


class TicketOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    customer_email: str
    subject: str
    body: str
    status: str
    category: str | None
    priority: str | None
    sentiment: str | None
    ai_summary: str | None
    created_at: datetime


class TriageResult(BaseModel):
    category: Literal["billing", "technical", "account", "feature_request", "other"]
    priority: Literal["low", "medium", "high", "urgent"]
    sentiment: Literal["positive", "neutral", "negative", "angry"]
    summary: str
