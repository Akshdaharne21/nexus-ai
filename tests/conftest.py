import math
import os
import re
import zlib
# Must be set BEFORE importing the app, so tests never touch Postgres or your real key
os.environ["DATABASE_URL"] = "sqlite://"
os.environ["ANTHROPIC_API_KEY"] = "test-key"
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from app.db import Base, get_db
from app.main import app
from app.schemas import TriageResult
@pytest.fixture
def client():
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    Base.metadata.create_all(engine)
    TestingSession = sessionmaker(bind=engine, expire_on_commit=False)
    def override_get_db():
        db = TestingSession()
        try:
            yield db
        finally:
            db.close()
    app.dependency_overrides[get_db] = override_get_db
    yield TestClient(app)  # no "with": skips the Postgres startup hook
    app.dependency_overrides.clear()
@pytest.fixture
def fake_triage(monkeypatch):
    """Replace the real AI call with a fixed answer."""
    def _set(result: TriageResult):
        monkeypatch.setattr("app.routers.tickets.triage_ticket", lambda subject, body: result)
    return _set
def _fake_embed(texts):
    """Word-hashing embedder: texts that share words get similar vectors. No model download."""
    vectors = []
    for text in texts:
        vec = [0.0] * 384
        for word in re.findall(r"[a-z]+", text.lower()):
            vec[zlib.crc32(word.encode()) % 384] += 1.0
        norm = math.sqrt(sum(x * x for x in vec)) or 1.0
        vectors.append([x / norm for x in vec])
    return vectors
@pytest.fixture
def fake_embeddings(monkeypatch):
    monkeypatch.setattr("app.services.embeddings.embed", _fake_embed)
