from app.services.chunking import chunk_text
def test_empty_text_gives_no_chunks():
    assert chunk_text("") == []
    assert chunk_text("   \n\n  ") == []
def test_short_text_is_one_chunk():
    assert chunk_text("Refunds within 30 days.") == ["Refunds within 30 days."]
def test_paragraphs_are_packed_up_to_the_limit():
    text = "aaaa aaaa\n\nbbbb bbbb\n\ncccc cccc"
    chunks = chunk_text(text, max_chars=22)
    assert chunks == ["aaaa aaaa\n\nbbbb bbbb", "cccc cccc"]
def test_long_paragraph_is_split_within_the_limit():
    text = "word " * 100
    chunks = chunk_text(text, max_chars=60)
    assert len(chunks) > 1
    assert all(len(c) <= 60 for c in chunks)
    assert " ".join(chunks).split() == text.split()  # nothing lost
