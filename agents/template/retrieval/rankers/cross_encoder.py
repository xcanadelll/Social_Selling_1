from __future__ import annotations
from typing import List
from ..pipeline import RankedDocument, RawDocument

class CrossEncoderRanker:
    def __init__(self, model_name: str = "cross-encoder/ms-marco-MiniLM-L-6-v2"):
        self.model_name = model_name

    def rank(self, docs: List[RawDocument]) -> List[RankedDocument]:
        ranked = []
        for idx, d in enumerate(sorted(docs, key=lambda x: x.id)):
            ranked.append(RankedDocument(doc=d, relevance=1.0 - idx * 0.02, rationale="mock score"))
        return ranked

__all__ = ["CrossEncoderRanker"]
