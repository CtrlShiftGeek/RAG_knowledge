import os
import json
import numpy as np
from pathlib import Path
import faiss
from typing import List, Tuple, Optional, Dict
import pickle
from core.config import settings


class VectorStore:
    def __init__(self):
        self.index_path = Path(settings.FAISS_INDEX_PATH)
        self.index_path.mkdir(exist_ok=True)
        self.index_file = self.index_path / "faiss.index"
        self.metadata_file = self.index_path / "metadata.pkl"
        self.dimension = settings.EMBEDDING_DIM
        self._index = None
        self._metadata = []

    @property
    def index(self):
        if self._index is None:
            self._load_index()
        return self._index

    def _load_index(self):
        if self.index_file.exists():
            self._index = faiss.read_index(str(self.index_file))
            with open(self.metadata_file, "rb") as f:
                self._metadata = pickle.load(f)
        else:
            self._index = faiss.IndexFlatL2(self.dimension)

    def _save_index(self):
        if self._index is not None:
            faiss.write_index(self._index, str(self.index_file))
            with open(self.metadata_file, "wb") as f:
                pickle.dump(self._metadata, f)

    def add_embedding(self, embedding_id: str, embedding: np.ndarray, metadata: dict):
        if self._index is None:
            self._load_index()

        embedding = np.array([embedding]).astype("float32")
        self._index.add(embedding)

        self._metadata.append({
            "id": embedding_id,
            **metadata
        })

        self._save_index()

    def add_embeddings(self, embeddings: np.ndarray, metadata_list: List[dict]):
        if self._index is None:
            self._load_index()

        embeddings = embeddings.astype("float32")
        self._index.add(embeddings)

        self._metadata.extend(metadata_list)
        self._save_index()

    def search(self, query_embedding: np.ndarray, k: int = 5) -> List[Tuple[int, float, dict]]:
        if self._index is None:
            self._load_index()

        if self._index.ntotal == 0:
            return []

        query_embedding = np.array([query_embedding]).astype("float32")
        distances, indices = self._index.search(query_embedding, min(k, self._index.ntotal))

        results = []
        for idx, distance in zip(indices[0], distances[0]):
            if idx < len(self._metadata):
                results.append((int(idx), float(distance), self._metadata[int(idx)]))

        return results

    def delete_embedding(self, embedding_id: str):
        pass

    def get_all_metadata(self) -> List[dict]:
        return self._metadata

    def reset(self):
        self._index = faiss.IndexFlatL2(self.dimension)
        self._metadata = []
        self._save_index()

    def get_stats(self) -> dict:
        if self._index is None:
            self._load_index()
        return {
            "total_vectors": self._index.ntotal if self._index else 0,
            "dimension": self.dimension
        }


vector_store = VectorStore()