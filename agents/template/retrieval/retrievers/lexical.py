from __future__ import annotations
from typing import List
from ..pipeline import RawDocument, RetrievalQuery

class LexicalRetriever:
    def __init__(self):
        pass

    def retrieve(self, rq: RetrievalQuery) -> List[RawDocument]:
        return [RawDocument(id="lex-1", content=f"Lexical result for {rq.query_text}", source="lexical", metadata={})]

__all__ = ["LexicalRetriever"]
