from sentence_transformers import SentenceTransformer

model: SentenceTransformer | None = None


def get_model() -> SentenceTransformer:
    global model
    if model is None:
        model = SentenceTransformer("all-MiniLM-L6-v2")
    return model


def embed(text: str) -> list[float]:
    return get_model().encode(text).tolist()
