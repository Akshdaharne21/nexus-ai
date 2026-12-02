import math
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.models_kb import Chunk
from app.services import embeddings
def _cosine(a: list[float], b: list[float]) -> float:
    dot = sum(x * y for x, y in zip(a, b))
    norm = math.sqrt(sum(x * x for x in a)) * math.sqrt(sum(y * y for y in b))
    return dot / norm if norm else 0.0
def search_chunks(db: Session, tenant_id: str, query: str, top_k: int = 4) -> list[tuple[Chunk, float]]:
    """Return the top_k chunks most similar to the query, as (chunk, score) with score 0..1."""
    query_vector = embeddings.embed([query])[0]
    if db.get_bind().dialect.name == "postgresql":
        # Real path: pgvector does the similarity search inside the database
        distance = Chunk.embedding.cosine_distance(query_vector)
        stmt = (
            select(Chunk, distance.label("distance"))
            .where(Chunk.tenant_id == tenant_id)
            .order_by(distance)
            .limit(top_k)
        )
        return [(chunk, 1 - float(dist)) for chunk, dist in db.execute(stmt).all()]
    # Fallback used by unit tests (SQLite has no vector type): compare in Python
    chunks = db.scalars(select(Chunk).where(Chunk.tenant_id == tenant_id)).all()
    scored = [(chunk, _cosine(query_vector, chunk.embedding)) for chunk in chunks]
    scored.sort(key=lambda pair: pair[1], reverse=True)
    return scored[:top_k]
