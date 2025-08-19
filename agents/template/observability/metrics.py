from __future__ import annotations
from typing import Any, Dict
from ..core.orchestrator import Orchestrator

KEY_ORDER = [
    "iterations","retrieval_calls","llm_calls","clarify_calls",
    "dense_latency_ms","dense_docs","dense_avg_score","vector_cached",
    "retrieved_tokens","generated_tokens","prompt_tokens",
    "guardrails_flagged_count",
    "fusion_count",
    "cost_prompt_usd","cost_completion_usd","cost_total_usd",
    "total_time_ms","chosen_model"
]

def export_metrics(orch: Orchestrator) -> Dict[str, Any]:
    """Return a stable JSON-serializable snapshot of orchestrator metrics.

    Adds derived total_time_ms if start/end present. Filters out non-serializable.
    """
    m = dict(orch.metrics)
    start = m.get("start_time")
    end = m.get("end_time")
    if start and end:
        m["total_time_ms"] = (end - start) * 1000
    # remove raw timestamps from snapshot for portability
    m.pop("start_time", None)
    m.pop("end_time", None)
    ordered = {k: m.get(k) for k in KEY_ORDER if k in m}
    # append any extra keys deterministically
    for k in sorted(m.keys()):
        if k not in ordered:
            ordered[k] = m[k]
    return ordered

__all__ = ["export_metrics"]
