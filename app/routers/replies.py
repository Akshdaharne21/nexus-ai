import uuid
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db import get_db
from app.models import Ticket
from app.routers.knowledge import _titles
from app.schemas_kb import DraftReplyOut, SearchHit
from app.services import reply as reply_service
from app.services import retrieval
router = APIRouter(prefix="/tickets", tags=["replies"])
@router.post("/{ticket_id}/draft-reply", response_model=DraftReplyOut)
def draft_ticket_reply(ticket_id: uuid.UUID, db: Session = Depends(get_db)):
    ticket = db.get(Ticket, ticket_id)
    if not ticket:
        raise HTTPException(404, "Ticket not found")
    hits = retrieval.search_chunks(db, ticket.tenant_id, f"{ticket.subject}\n{ticket.body}", top_k=4)
    if not hits:
        raise HTTPException(409, "Knowledge base is empty. Add documents with POST /knowledge/documents first.")
    try:
        draft = reply_service.draft_reply(ticket.subject, ticket.body, [c.content for c, _ in hits])
    except reply_service.DraftingError:
        raise HTTPException(503, "Reply drafting is unavailable right now")
    titles = _titles(db, [chunk.document_id for chunk, _ in hits])
    sources = [
        SearchHit(chunk_id=chunk.id, document_id=chunk.document_id,
                  document_title=titles.get(chunk.document_id, ""),
                  content=chunk.content, score=round(score, 4))
        for chunk, score in hits
    ]
    return DraftReplyOut(ticket_id=ticket.id, draft=draft, sources=sources)
