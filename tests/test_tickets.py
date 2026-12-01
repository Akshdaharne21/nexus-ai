import uuid

from app.schemas import TriageResult

TICKET = {
    "customer_email": "ria@acme.com",
    "subject": "Charged twice this month!!",
    "body": "I was billed twice for my Pro plan. Fix this now.",
}

BILLING = TriageResult(
    category="billing", priority="high", sentiment="angry",
    summary="Customer was charged twice for the Pro plan.",
)


def test_create_ticket_saves_ai_labels(client, fake_triage):
    fake_triage(BILLING)
    r = client.post("/tickets", json=TICKET)
    assert r.status_code == 201
    data = r.json()
    assert data["category"] == "billing"
    assert data["priority"] == "high"
    assert data["sentiment"] == "angry"
    assert data["status"] == "open"


def test_get_ticket_by_id(client, fake_triage):
    fake_triage(BILLING)
    ticket_id = client.post("/tickets", json=TICKET).json()["id"]
    r = client.get(f"/tickets/{ticket_id}")
    assert r.status_code == 200
    assert r.json()["subject"] == TICKET["subject"]


def test_unknown_ticket_returns_404(client):
    assert client.get(f"/tickets/{uuid.uuid4()}").status_code == 404


def test_list_filters_by_priority(client, fake_triage):
    fake_triage(BILLING)
    client.post("/tickets", json=TICKET)
    fake_triage(TriageResult(category="other", priority="low", sentiment="neutral", summary="x"))
    client.post("/tickets", json=TICKET)

    high = client.get("/tickets", params={"priority": "high"}).json()
    assert len(high) == 1
    assert high[0]["priority"] == "high"
    assert len(client.get("/tickets").json()) == 2


def test_missing_field_is_rejected(client):
    r = client.post("/tickets", json={"subject": "no email or body"})
    assert r.status_code == 422