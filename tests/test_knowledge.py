import uuid
REFUND = {"title": "Refund policy",
          "content": "Refund policy: customers can request a refund within 30 days of purchase."}
SHIPPING = {"title": "Shipping policy",
            "content": "Shipping policy: orders ship within 2 business days."}
def test_add_document_creates_chunks(client, fake_embeddings):
    r = client.post("/knowledge/documents", json=REFUND)
    assert r.status_code == 201
    assert r.json()["chunk_count"] == 1
    assert r.json()["title"] == "Refund policy"
def test_blank_document_is_rejected(client, fake_embeddings):
    r = client.post("/knowledge/documents", json={"title": "Empty", "content": "   \n\n  "})
    assert r.status_code == 422
def test_list_documents(client, fake_embeddings):
    client.post("/knowledge/documents", json=REFUND)
    client.post("/knowledge/documents", json=SHIPPING)
    titles = {d["title"] for d in client.get("/knowledge/documents").json()}
    assert titles == {"Refund policy", "Shipping policy"}
def test_search_returns_the_most_relevant_chunk_first(client, fake_embeddings):
    client.post("/knowledge/documents", json=REFUND)
    client.post("/knowledge/documents", json=SHIPPING)
    hits = client.post("/knowledge/search",
                       json={"query": "I want a refund for my purchase", "top_k": 2}).json()
    assert hits[0]["document_title"] == "Refund policy"
    assert hits[0]["score"] > hits[1]["score"]
def test_delete_document_removes_its_chunks(client, fake_embeddings):
    doc_id = client.post("/knowledge/documents", json=REFUND).json()["id"]
    assert client.delete(f"/knowledge/documents/{doc_id}").status_code == 204
    assert client.get("/knowledge/documents").json() == []
    hits = client.post("/knowledge/search", json={"query": "refund"}).json()
    assert hits == []
def test_delete_unknown_document_returns_404(client):
    assert client.delete(f"/knowledge/documents/{uuid.uuid4()}").status_code == 404
