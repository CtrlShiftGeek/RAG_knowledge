from rank_bm25 import BM25Okapi
import numpy as np
from typing import List, Tuple, Dict
from sqlalchemy import select
from core.database import sync_session_maker
from models.document import DocumentChunk
from core.config import settings


class BM25Retrieval:
    def __init__(self):
        self.chunk_index = {}
        self.bm25 = None

    def _load_chunks(self) -> List[DocumentChunk]:
        with sync_session_maker() as db:
            result = db.execute(select(DocumentChunk))
            chunks = result.scalars().all()
            return list(chunks)

    def build_index(self):
        chunks = self._load_chunks()

        if not chunks:
            self.bm25 = None
            return

        self.chunk_index = {str(chunk.id): chunk for chunk in chunks}
        corpus = [chunk.content for chunk in chunks]
        self.bm25 = BM25Okapi(corpus)

    def search(self, query: str, top_k: int = 20) -> List[Tuple[str, float, Dict]]:
        if self.bm25 is None:
            self.build_index()

        if self.bm25 is None or not self.chunk_index:
            return []

        query_tokens = query.lower().split()
        scores = self.bm25.get_scores(query_tokens)

        top_indices = np.argsort(scores)[::-1][:top_k]

        results = []
        for idx in top_indices:
            if idx < len(self.chunk_index):
                chunk_id = list(self.chunk_index.keys())[idx]
                chunk = self.chunk_index[chunk_id]
                results.append((
                    chunk_id,
                    float(scores[idx]),
                    {
                        "content": chunk.content,
                        "document_id": str(chunk.document_id),
                        "chunk_index": chunk.chunk_index,
                        "page_number": chunk.page_number
                    }
                ))

        return results

    def reset(self):
        self.chunk_index = {}
        self.bm25 = None


bm25_retrieval = BM25Retrieval()