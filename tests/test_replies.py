import uuid
from app.schemas import TriageResult
from app.services import reply as reply_service
TICKET = {"customer_email": "ria@acme.com", "subject": "Refund please",
          "body": "I want a refund for my purchase, it arrived broken."}
OTHER = TriageResult(category="billing", priority="medium", sentiment="neutral", summary="x")
REFUND = {"title": "Refund policy",
          "content": "Refund policy: customers can request a refund within 30 days of purchase."}
SHIPPING = {"title": "Shipping policy",
            "content": "Shipping policy: orders ship within 2 business days."}
def make_ticket(client, fake_triage):
    fake_triage(OTHER)
    return client.post("/tickets", json=TICKET).json()["id"]
def test_draft_reply_uses_the_relevant_document(client, fake_triage, fake_embeddings, monkeypatch):
    captured = {}
    def fake_draft(subject, body, excerpts):
        captured["excerpts"] = excerpts
        return "Hi Ria, you can get a refund within 30 days. Support Team"
    monkeypatch.setattr("app.services.reply.draft_reply", fake_draft)
    client.post("/knowledge/documents", json=REFUND)
    client.post("/knowledge/documents", json=SHIPPING)
    ticket_id = make_ticket(client, fake_triage)
    r = client.post(f"/tickets/{ticket_id}/draft-reply")
    assert r.status_code == 200
    data = r.json()
    assert "refund" in data["draft"].lower()
    assert data["sources"][0]["document_title"] == "Refund policy"
    assert "refund" in captured["excerpts"][0].lower()  # the model was given the right excerpt first
def test_draft_reply_unknown_ticket_returns_404(client, fake_embeddings):
    assert client.post(f"/tickets/{uuid.uuid4()}/draft-reply").status_code == 404
def test_draft_reply_with_empty_knowledge_base_returns_409(client, fake_triage, fake_embeddings):
    ticket_id = make_ticket(client, fake_triage)
    assert client.post(f"/tickets/{ticket_id}/draft-reply").status_code == 409
def test_draft_reply_returns_503_when_ai_fails(client, fake_triage, fake_embeddings, monkeypatch):
    def broken(subject, body, excerpts):
        raise reply_service.DraftingError("boom")
    monkeypatch.setattr("app.services.reply.draft_reply", broken)
    client.post("/knowledge/documents", json=REFUND)
    ticket_id = make_ticket(client, fake_triage)
    assert client.post(f"/tickets/{ticket_id}/draft-reply").status_code == 503
