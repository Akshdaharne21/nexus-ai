import uuid
from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field
class DocumentCreate(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    content: str = Field(min_length=1)
class DocumentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    title: str
    created_at: datetime
class DocumentCreated(DocumentOut):
    chunk_count: int
class SearchRequest(BaseModel):
    query: str = Field(min_length=1)
    top_k: int = Field(default=4, ge=1, le=20)
class SearchHit(BaseModel):
    chunk_id: uuid.UUID
    document_id: uuid.UUID
    document_title: str
    content: str
    score: float
class DraftReplyOut(BaseModel):
    ticket_id: uuid.UUID
    draft: str
    sources: list[SearchHit]
