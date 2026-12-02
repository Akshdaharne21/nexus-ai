from functools import lru_cache
MODEL_NAME = "BAAI/bge-small-en-v1.5"
@lru_cache(maxsize=1)
def _model():
    # Imported lazily: the first call downloads the model (~100 MB) and tests never reach this
    from fastembed import TextEmbedding
    return TextEmbedding(model_name=MODEL_NAME)
def embed(texts: list[str]) -> list[list[float]]:
    """Turn texts into 384-number vectors. Similar meaning gives nearby vectors."""
    return [vector.tolist() for vector in _model().embed(texts)]
