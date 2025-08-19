from __future__ import annotations
from typing import List, Tuple
from ..pipeline import RawDocument, RetrievalQuery
import math
import os
import time

try:
    from sentence_transformers import SentenceTransformer  # type: ignore
except Exception:  # noqa: broad
    SentenceTransformer = None  # type: ignore

def _cosine(a: List[float], b: List[float]) -> float:
    if not a or not b or len(a) != len(b):
        return 0.0
    dot = sum(x*y for x,y in zip(a,b))
    na = math.sqrt(sum(x*x for x in a)) or 1.0
    nb = math.sqrt(sum(y*y for y in b)) or 1.0
    return dot / (na*nb)

class DenseRetriever:
    def __init__(self, model_name: str = "all-MiniLM-L6-v2", corpus: List[Tuple[str,str]] | None = None, use_vector_cache: bool | None = None):
        """Simple embedding retriever.

        corpus: list of (doc_id, text). If None, uses a tiny demo corpus.
        Falls back to mock result if sentence_transformers not installed.
        """
        self.model_name = model_name
        self._model = None
        self._embeddings: List[List[float]] = []
        self._docs: List[Tuple[str,str]] = corpus or [
            ("d1","Retrieval augmented generation improves grounding of LLM outputs with external knowledge."),
            ("d2","Compression and re-ranking steps help keep only the most relevant context within token limits."),
            ("d3","Guardrails include validation, safety filters and structured output enforcement."),
            ("d4","Dynamic model selection balances cost and quality using heuristics and projected token usage."),
        ]
        # initialize embeddings & optional vector store (correctly indented)
        self._init_embeddings(use_vector_cache)
        # persistence handling
        try:
            from ...config.settings import get_settings
            settings = get_settings()
            if getattr(settings, 'enable_vector_persist', False) and getattr(settings, 'enable_vector_cache', False):
                base_path = getattr(settings, 'vector_store_path', 'data/vector_store')
                os.makedirs(base_path, exist_ok=True)
                # attempt save if newly built
                if hasattr(self, '_vs') and getattr(self, '_vs') is not None:
                    try:
                        self._vs.save(os.path.join(base_path, 'dense'))  # type: ignore
                    except Exception:
                        pass
        except Exception:
            pass

    def _init_embeddings(self, use_vector_cache: bool | None) -> None:
        if SentenceTransformer is None:
            return
        try:
            self._model = SentenceTransformer(self.model_name)
            texts = [t for _, t in self._docs]
            embs = self._model.encode(texts)  # type: ignore
            # convert to python lists
            self._embeddings = [list(map(float, v)) for v in embs]
            # optional vector cache
            if use_vector_cache is None:
                # lazy import settings only if needed
                try:
                    from ...config.settings import get_settings
                    use_vector_cache = get_settings().enable_vector_cache
                except Exception:
                    use_vector_cache = False
            if use_vector_cache:
                try:
                    from ..vector_store import VectorStore
                    dim = len(self._embeddings[0]) if self._embeddings else 0
                    self._vs = VectorStore(dim=dim)
                    for (doc_id, _), vec in zip(self._docs, self._embeddings):
                        self._vs.add(doc_id, vec)
                except Exception:
                    self._vs = None  # type: ignore
        except Exception:
            self._model = None
            self._embeddings = []
            self._vs = None  # type: ignore

    def retrieve(self, rq: RetrievalQuery) -> List[RawDocument]:
        start = time.time()
        used_cache = False
        avg_score: float = 0.0
        min_score = None
        max_score = None
        std_score = None
        docs: List[RawDocument]

        if self._model and self._embeddings:
            try:
                q_emb = self._model.encode([rq.query_text])[0]  # type: ignore
                q_vec = list(map(float, q_emb))
                if hasattr(self, "_vs") and getattr(self, "_vs") is not None:
                    hits = self._vs.query(q_vec, k=rq.k_dense)  # type: ignore
                    doc_map = {doc_id: text for doc_id, text in self._docs}
                    used_cache = True
                    docs = [
                        RawDocument(
                            id=doc_id,
                            content=doc_map.get(doc_id, ""),
                            source="dense",
                            metadata={"model": self.model_name, "score": float(score), "cached": True},
                        )
                        for doc_id, score in hits
                    ]
                else:
                    scored = []
                    for (doc_id, text), emb in zip(self._docs, self._embeddings):
                        score = _cosine(q_vec, emb)
                        scored.append((score, doc_id, text))
                    scored.sort(reverse=True)
                    top = scored[: rq.k_dense]
                    docs = [
                        RawDocument(
                            id=doc_id,
                            content=text,
                            source="dense",
                            metadata={"model": self.model_name, "score": float(score)},
                        )
                        for score, doc_id, text in top
                    ]
                if docs:
                    scores = [float(d.metadata.get("score", 0.0)) for d in docs]
                    avg_score = sum(scores) / len(scores)
                    min_score = min(scores)
                    max_score = max(scores)
                    if len(scores) > 1:
                        import math as _m
                        mean = avg_score
                        var = sum((s - mean) ** 2 for s in scores) / (len(scores) - 1)
                        std_score = _m.sqrt(var)
                elapsed = (time.time() - start) * 1000
                self.last_stats = {
                    "dense_latency_ms": elapsed,
                    "dense_docs": len(docs),
                    "dense_avg_score": avg_score,
                    "vector_cached": 1 if used_cache else 0,
                    "dense_score_min": min_score,
                    "dense_score_max": max_score,
                    "dense_score_std": std_score,
                }
                return docs
            except Exception:
                pass

        # fallback mock path
        docs = [
            RawDocument(
                id="dense-mock",
                content=f"[mock dense] {rq.query_text}",
                source="dense",
                metadata={"model": self.model_name, "mock": True},
            )
        ]
        elapsed = (time.time() - start) * 1000
        self.last_stats = {
            "dense_latency_ms": elapsed,
            "dense_docs": len(docs),
            "dense_avg_score": avg_score,
            "vector_cached": 0,
            "dense_score_min": min_score,
            "dense_score_max": max_score,
            "dense_score_std": std_score,
        }
        return docs

__all__ = ["DenseRetriever"]
