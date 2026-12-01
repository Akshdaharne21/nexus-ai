from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.db import Base, engine
from app.routers import tickets


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(engine)  # replaced by Alembic migrations later
    yield


app = FastAPI(title="NEXUS AI", version="0.1.0", lifespan=lifespan)
app.include_router(tickets.router)


@app.get("/health")
def health():
    return {"status": "ok"}
