from sentence_transformers import SentenceTransformer
from core.config import settings
import numpy as np

_embedding_model = None


def get_embedding_model():
    global _embedding_model
    if _embedding_model is None:
        _embedding_model = SentenceTransformer(settings.EMBEDDING_MODEL)
    return _embedding_model


class EmbeddingService:
    def __init__(self):
        self.model = get_embedding_model()
        self.dimension = settings.EMBEDDING_DIM

    def embed_query(self, text: str) -> np.ndarray:
        embedding = self.model.encode(text, convert_to_numpy=True)
        return embedding

    def embed_documents(self, texts: list[str]) -> np.ndarray:
        embeddings = self.model.encode(texts, convert_to_numpy=True, show_progress_bar=True)
        return embeddings


embedding_service = EmbeddingService()