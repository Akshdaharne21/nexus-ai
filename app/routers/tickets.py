import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import Ticket
from app.schemas import TicketCreate, TicketOut
from app.services.triage import triage_ticket

router = APIRouter(prefix="/tickets", tags=["tickets"])


@router.post("", response_model=TicketOut, status_code=201)
def create_ticket(payload: TicketCreate, db: Session = Depends(get_db)):
    result = triage_ticket(payload.subject, payload.body)
    ticket = Ticket(
        **payload.model_dump(),
        category=result.category,
        priority=result.priority,
        sentiment=result.sentiment,
        ai_summary=result.summary,
    )
    db.add(ticket)
    db.commit()
    return ticket


@router.get("", response_model=list[TicketOut])
def list_tickets(status: str | None = None, priority: str | None = None,
                 limit: int = 50, db: Session = Depends(get_db)):
    stmt = select(Ticket).order_by(Ticket.created_at.desc()).limit(min(limit, 200))
    if status:
        stmt = stmt.where(Ticket.status == status)
    if priority:
        stmt = stmt.where(Ticket.priority == priority)
    return db.scalars(stmt).all()


@router.get("/{ticket_id}", response_model=TicketOut)
def get_ticket(ticket_id: uuid.UUID, db: Session = Depends(get_db)):
    ticket = db.get(Ticket, ticket_id)
    if not ticket:
        raise HTTPException(404, "Ticket not found")
    return ticket
