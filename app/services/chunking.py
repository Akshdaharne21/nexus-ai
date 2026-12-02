import re
def chunk_text(text: str, max_chars: int = 800) -> list[str]:
    """Split text into chunks of at most max_chars, keeping paragraphs together where possible."""
    paragraphs = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]
    chunks: list[str] = []
    current = ""
    for para in paragraphs:
        # A paragraph longer than the limit is cut at word boundaries
        while len(para) > max_chars:
            cut = para.rfind(" ", 0, max_chars)
            if cut <= 0:
                cut = max_chars
            piece, para = para[:cut].strip(), para[cut:].strip()
            if current:
                chunks.append(current)
                current = ""
            if piece:
                chunks.append(piece)
        if not para:
            continue
        if current and len(current) + 2 + len(para) > max_chars:
            chunks.append(current)
            current = para
        else:
            current = f"{current}\n\n{para}" if current else para
    if current:
        chunks.append(current)
    return chunks
