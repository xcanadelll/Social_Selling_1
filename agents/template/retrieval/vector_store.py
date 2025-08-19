from __future__ import annotations
"""Lightweight vector store abstraction.

Features:
- Optional FAISS (if installed) for inner product / L2 search
- Fallback pure Python cosine similarity
- Simple add() and query() APIs
- In-memory only; can be swapped out
"""
from typing import List, Tuple, Sequence
import os
import json
import math

try:
    import faiss  # type: ignore
except Exception:  # noqa: broad
    faiss = None  # type: ignore


def _cosine(a: Sequence[float], b: Sequence[float]) -> float:
    if not a or not b or len(a) != len(b):
        return 0.0
    dot = sum(x*y for x,y in zip(a,b))
    na = math.sqrt(sum(x*x for x in a)) or 1.0
    nb = math.sqrt(sum(y*y for y in b)) or 1.0
    return dot / (na*nb)

class VectorStore:
    def __init__(self, dim: int, use_faiss: bool | None = None):
        self.dim = dim
        self._ids: List[str] = []
        self._vectors: List[List[float]] = []
        self._faiss_index = None
        if use_faiss is None:
            use_faiss = faiss is not None
        if use_faiss and faiss is not None:
            self._faiss_index = faiss.IndexFlatIP(dim)  # inner product, expects normalized vectors

    def add(self, doc_id: str, vector: Sequence[float]):
        if len(vector) != self.dim:
            raise ValueError("Vector dimensionality mismatch")
        v = list(map(float, vector))
        self._ids.append(doc_id)
        self._vectors.append(v)
        if self._faiss_index is not None:
            import numpy as np  # local import
            x = np.array([v], dtype='float32')
            # normalize for cosine-like similarity
            norm = math.sqrt((x * x).sum()) or 1.0
            x /= norm
            self._faiss_index.add(x)

    def query(self, vector: Sequence[float], k: int = 5) -> List[Tuple[str, float]]:
        if not self._ids:
            return []
        if self._faiss_index is not None:
            import numpy as np
            q = np.array([vector], dtype='float32')
            norm = math.sqrt((q * q).sum()) or 1.0
            q /= norm
            D, I = self._faiss_index.search(q, min(k, len(self._ids)))
            results = []
            for score, idx in zip(D[0], I[0]):
                if idx == -1:
                    continue
                results.append((self._ids[idx], float(score)))
            return results
        # fallback python cosine
        qv = list(map(float, vector))
        scored = [(_cosine(qv, v), doc_id) for doc_id, v in zip(self._ids, self._vectors)]
        scored.sort(reverse=True)
        return [(doc_id, score) for score, doc_id in scored[:k]]

    # ---------------- Persistence -----------------
    def save(self, path: str) -> None:
        os.makedirs(path, exist_ok=True)
        meta = {"dim": self.dim, "ids": self._ids}
        with open(os.path.join(path, "meta.json"), "w", encoding="utf-8") as f:
            json.dump(meta, f)
        with open(os.path.join(path, "vectors.json"), "w", encoding="utf-8") as f:
            json.dump(self._vectors, f)
        if self._faiss_index is not None:
            try:
                faiss.write_index(self._faiss_index, os.path.join(path, "index.faiss"))  # type: ignore
            except Exception:
                pass

    @classmethod
    def load(cls, path: str) -> "VectorStore":
        meta_path = os.path.join(path, "meta.json")
        vectors_path = os.path.join(path, "vectors.json")
        if not os.path.exists(meta_path) or not os.path.exists(vectors_path):
            raise FileNotFoundError("Vector store files not found")
        with open(meta_path, "r", encoding="utf-8") as f:
            meta = json.load(f)
        with open(vectors_path, "r", encoding="utf-8") as f:
            vectors = json.load(f)
        store = cls(dim=meta["dim"], use_faiss=False)
        store._ids = meta["ids"]
        store._vectors = vectors
        # attempt faiss reload
        faiss_index_path = os.path.join(path, "index.faiss")
        if faiss is not None and os.path.exists(faiss_index_path):
            try:
                store._faiss_index = faiss.read_index(faiss_index_path)  # type: ignore
            except Exception:
                store._faiss_index = None
        return store

__all__ = ["VectorStore"]
