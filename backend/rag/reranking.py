from sentence_transformers import CrossEncoder
from typing import List, Tuple, Dict
import numpy as np

_cross_encoder = None


def get_cross_encoder():
    global _cross_encoder
    if _cross_encoder is None:
        _cross_encoder = CrossEncoder("cross-encoder/ms-marco-MiniLM-L-6-v2")
    return _cross_encoder


class Reranker:
    def __init__(self):
        self.model = get_cross_encoder()

    def rerank(
        self,
        query: str,
        results: List[Tuple[str, float, Dict]],
        top_k: int = 5
    ) -> List[Tuple[str, float, Dict]]:
        if not results:
            return []

        pairs = [(query, result[2].get("content", "")) for result in results]
        scores = self.model.predict(pairs)

        reranked = []
        for idx, score in enumerate(scores):
            original_result = results[idx]
            reranked.append((
                original_result[0],
                float(score),
                original_result[2]
            ))

        reranked.sort(key=lambda x: x[1], reverse=True)

        return reranked[:top_k]


reranker = Reranker()