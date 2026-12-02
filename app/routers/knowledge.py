import uuid
from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy import delete, select
from sqlalchemy.orm import Session
from app.db import get_db
from app.models_kb import Chunk, Document
from app.schemas_kb import (
    DocumentCreate,
    DocumentCreated,
    DocumentOut,
    SearchHit,
    SearchRequest,
)
from app.services import embeddings, retrieval
from app.services.chunking import chunk_text
router = APIRouter(prefix="/knowledge", tags=["knowledge"])
TENANT = "demo"  # real per-tenant auth comes in a later session
@router.post("/documents", response_model=DocumentCreated, status_code=201)
def add_document(payload: DocumentCreate, db: Session = Depends(get_db)):
    pieces = chunk_text(payload.content)
    if not pieces:
        raise HTTPException(422, "Document has no text")
    vectors = embeddings.embed(pieces)
    doc = Document(tenant_id=TENANT, title=payload.title)
    db.add(doc)
    db.flush()  # gives doc an id before the chunks reference it
    for position, (text, vector) in enumerate(zip(pieces, vectors)):
        db.add(Chunk(document_id=doc.id, tenant_id=TENANT, position=position,
                     content=text, embedding=vector))
    db.commit()
    return DocumentCreated(id=doc.id, title=doc.title, created_at=doc.created_at,
                           chunk_count=len(pieces))
@router.get("/documents", response_model=list[DocumentOut])
def list_documents(db: Session = Depends(get_db)):
    stmt = select(Document).where(Document.tenant_id == TENANT).order_by(Document.created_at.desc())
    return db.scalars(stmt).all()
@router.delete("/documents/{document_id}", status_code=204)
def delete_document(document_id: uuid.UUID, db: Session = Depends(get_db)):
    doc = db.get(Document, document_id)
    if not doc or doc.tenant_id != TENANT:
        raise HTTPException(404, "Document not found")
    db.execute(delete(Chunk).where(Chunk.document_id == document_id))
    db.delete(doc)
    db.commit()
    return Response(status_code=204)
@router.post("/search", response_model=list[SearchHit])
def search(payload: SearchRequest, db: Session = Depends(get_db)):
    hits = retrieval.search_chunks(db, TENANT, payload.query, payload.top_k)
    titles = _titles(db, [chunk.document_id for chunk, _ in hits])
    return [
        SearchHit(chunk_id=chunk.id, document_id=chunk.document_id,
                  document_title=titles.get(chunk.document_id, ""),
                  content=chunk.content, score=round(score, 4))
        for chunk, score in hits
    ]
def _titles(db: Session, document_ids: list[uuid.UUID]) -> dict[uuid.UUID, str]:
    if not document_ids:
        return {}
    docs = db.scalars(select(Document).where(Document.id.in_(set(document_ids)))).all()
    return {d.id: d.title for d in docs}
