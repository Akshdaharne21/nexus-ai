
import json
from types import SimpleNamespace

from app.services import triage


def fake_claude(monkeypatch, text=None, error=None):
    def create(**kwargs):
        if error:
            raise error
        return SimpleNamespace(content=[SimpleNamespace(text=text)])
    client = SimpleNamespace(messages=SimpleNamespace(create=create))
    monkeypatch.setattr(triage, "_client", client)


GOOD = {"category": "technical", "priority": "urgent", "sentiment": "negative",
        "summary": "Dashboard outage."}


def test_valid_json_is_parsed(monkeypatch):
    fake_claude(monkeypatch, text=json.dumps(GOOD))
    result = triage.triage_ticket("Down", "Cannot log in")
    assert result.category == "technical"
    assert result.priority == "urgent"


def test_markdown_fences_are_stripped(monkeypatch):
    fake_claude(monkeypatch, text="```json\n" + json.dumps(GOOD) + "\n```")
    assert triage.triage_ticket("Down", "x").category == "technical"


def test_api_error_returns_fallback(monkeypatch):
    fake_claude(monkeypatch, error=RuntimeError("API is down"))
    assert triage.triage_ticket("x", "y") == triage.FALLBACK


def test_invalid_category_is_rejected(monkeypatch):
    bad = {**GOOD, "category": "made_up_category"}
    fake_claude(monkeypatch, text=json.dumps(bad))
    assert triage.triage_ticket("x", "y") == triage.FALLBACK


def test_non_json_reply_returns_fallback(monkeypatch):
    fake_claude(monkeypatch, text="Sure! This looks like a billing issue.")
    assert triage.triage_ticket("x", "y") == triage.FALLBACK
