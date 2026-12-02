from contextlib import asynccontextmanager
from fastapi import FastAPI
from sqlalchemy import text
from app.db import Base, engine
from app.routers import knowledge, replies, tickets
@asynccontextmanager
async def lifespan(app: FastAPI):
    if engine.dialect.name == "postgresql":
        with engine.begin() as conn:
            conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
    Base.metadata.create_all(engine)  # replaced by Alembic migrations later
    yield
app = FastAPI(title="NEXUS AI", version="0.2.0", lifespan=lifespan)
app.include_router(tickets.router)
app.include_router(knowledge.router)
app.include_router(replies.router)
@app.get("/health")
def health():
    return {"status": "ok"}
