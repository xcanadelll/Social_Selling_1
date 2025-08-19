from __future__ import annotations
from typing import List, Dict, Any
from pydantic import BaseModel, Field

class RetrievalQuery(BaseModel):
    query_text: str
    filters: Dict[str, Any] = Field(default_factory=dict)
    k_dense: int = 8
    k_lexical: int = 8

class RawDocument(BaseModel):
    id: str
    content: str
    source: str
    metadata: Dict[str, Any] = Field(default_factory=dict)

class RankedDocument(BaseModel):
    doc: RawDocument
    relevance: float
    rationale: str | None = None

class CompressedContext(BaseModel):
    merged_text: str
    citations: List[Dict[str, Any]]
    token_estimate: int

class RetrievalPipeline:
    def __init__(self, dense_retriever=None, lexical_retriever=None, ranker=None, compressor=None, hybrid_dense_weight: float = 0.6, hybrid_lex_weight: float = 0.4):
        self.dense = dense_retriever
        self.lexical = lexical_retriever
        self.ranker = ranker
        self.compressor = compressor
        self.hybrid_dense_weight = hybrid_dense_weight
        self.hybrid_lex_weight = hybrid_lex_weight
        self.last_fusion_stats: Dict[str, Any] = {}

    def run(self, rq: RetrievalQuery) -> CompressedContext:
        dense_docs = self._run_dense(rq) if self.dense else []
        lexical_docs = self._run_lexical(rq) if self.lexical else []
        candidates = self._merge(dense_docs, lexical_docs)
        gated = self._gate(candidates)
        ranked = self._rank(gated)
        fused = self._fuse(ranked)
        compressed = self._compress(fused)
        return compressed

    def _run_dense(self, rq: RetrievalQuery) -> List[RawDocument]:
        if self.dense:
            return self.dense.retrieve(rq)  # type: ignore
        return []

    def _run_lexical(self, rq: RetrievalQuery) -> List[RawDocument]:
        if self.lexical:
            return self.lexical.retrieve(rq)  # type: ignore
        return []

    def _merge(self, a: List[RawDocument], b: List[RawDocument]) -> List[RawDocument]:
        existing = set()
        merged = []
        for doc in a + b:
            if doc.id not in existing:
                merged.append(doc)
                existing.add(doc.id)
        return merged

    def _gate(self, docs: List[RawDocument]) -> List[RawDocument]:
        # simple gating placeholder
        return docs

    def _rank(self, docs: List[RawDocument]) -> List[RankedDocument]:
        if self.ranker:
            return self.ranker.rank(docs)  # type: ignore
        return [RankedDocument(doc=d, relevance=1.0 - idx * 0.05) for idx, d in enumerate(docs)]

    def _fuse(self, ranked: List[RankedDocument]) -> List[RankedDocument]:
        # If both sources present, apply weighted fusion by normalizing within source groups
        if not ranked:
            return ranked
        by_source: Dict[str, List[RankedDocument]] = {}
        for r in ranked:
            by_source.setdefault(r.doc.source, []).append(r)
        if len(by_source.keys()) < 2:
            return ranked  # nothing to hybridize
        # normalize relevance within each source group to [0,1]
        fused: List[RankedDocument] = []
        for src, group in by_source.items():
            vals = [g.relevance for g in group]
            mx = max(vals) or 1.0
            mn = min(vals)
            span = (mx - mn) or 1.0
            for g in group:
                norm = (g.relevance - mn) / span
                weight = self.hybrid_dense_weight if src == "dense" else self.hybrid_lex_weight
                g.relevance = norm * weight
                fused.append(g)
        fused.sort(key=lambda r: r.relevance, reverse=True)
        # capture stats
        self.last_fusion_stats = {
            "fusion_sources": list(by_source.keys()),
            "fusion_weights": {"dense": self.hybrid_dense_weight, "lexical": self.hybrid_lex_weight},
            "fusion_count": len(fused),
        }
        return fused

    def _compress(self, ranked: List[RankedDocument]) -> CompressedContext:
        if self.compressor:
            return self.compressor.compress(ranked)  # type: ignore
        merged_text = "\n".join(r.doc.content for r in ranked)
        citations = [{"id": r.doc.id, "source": r.doc.source, "score": r.relevance} for r in ranked]
        return CompressedContext(merged_text=merged_text, citations=citations, token_estimate=len(merged_text.split()))

__all__ = [
    "RetrievalPipeline",
    "RetrievalQuery",
    "RawDocument",
    "RankedDocument",
    "CompressedContext",
]
