from __future__ import annotations
from typing import Optional
from .settings import get_settings

# Lazy singletons
_retrieval_pipeline = None
_llm_strategy = None
_guard_chain = None


def get_retrieval_pipeline():
    from ..retrieval.pipeline import RetrievalPipeline
    from ..retrieval.retrievers.dense import DenseRetriever
    from ..retrieval.retrievers.lexical import LexicalRetriever
    from ..retrieval.rankers.cross_encoder import CrossEncoderRanker
    from ..retrieval.compressors.basic import BasicCompressor

    global _retrieval_pipeline
    if _retrieval_pipeline is not None:
        return _retrieval_pipeline

    settings = get_settings()
    if not settings.enable_rag:
        _retrieval_pipeline = RetrievalPipeline()  # no components
        return _retrieval_pipeline

    dense = DenseRetriever() if settings.enable_rag else None
    lexical = LexicalRetriever() if settings.enable_rag else None
    ranker = CrossEncoderRanker() if settings.enable_rerank else None
    compressor = BasicCompressor() if settings.enable_compression else None

    _retrieval_pipeline = RetrievalPipeline(
        dense_retriever=dense,
        lexical_retriever=lexical,
        ranker=ranker,
    compressor=compressor,
    hybrid_dense_weight=settings.hybrid_dense_weight,
    hybrid_lex_weight=settings.hybrid_lex_weight,
    )
    return _retrieval_pipeline


def get_llm_strategy():
    global _llm_strategy
    if _llm_strategy is not None:
        return _llm_strategy
    settings = get_settings()
    if not settings.enable_llm:
        _llm_strategy = None
        return _llm_strategy
    try:
        from ..llm.strategy import LLMStrategy
        _llm_strategy = LLMStrategy()  # would inject client based on settings
    except Exception as e:  # fallback silent degrade
        print("[WARN] LLMStrategy init failed:", e)
        _llm_strategy = None
    return _llm_strategy


def get_guard_chain():
    global _guard_chain
    if _guard_chain is not None:
        return _guard_chain
    settings = get_settings()
    if not settings.enable_guardrails:
        _guard_chain = None
        return _guard_chain
    try:
        from ..llm.guards import (
            basic_guard,
            guard_empty_output,
            guard_length,
            guard_pii_simple,
            guard_leakage,
        )
        _guard_chain = [
            guard_empty_output,  # run first (cheap)
            basic_guard,
            guard_length,
            guard_pii_simple,
            guard_leakage,
        ]
    except Exception as e:
        print("[WARN] guard chain init failed:", e)
        _guard_chain = None
    return _guard_chain

__all__ = [
    "get_retrieval_pipeline",
    "get_llm_strategy",
    "get_guard_chain",
]
