import pytest
from agents.template.core.orchestrator import Orchestrator, handle_retrieve
from agents.template.core.domain import AgentState, AgentPhase, Decision, DecisionType
from agents.template.observability.metrics import export_metrics

from agents.template.core.domain import Goal

def test_dense_metrics_present():
    # Minimal valid Goal for AgentState
    goal = Goal(original_query="test", normalized="test", intent="info")
    state = AgentState(goal=goal, phase=AgentPhase.RETRIEVE, decisions=[], tokens_retrieved=0, tokens_generated=0, tokens_prompt=0)
    orch = Orchestrator()
    orch.register(DecisionType.RETRIEVE, handle_retrieve)
    # Simulate a retrieval decision
    decision = Decision(type=DecisionType.RETRIEVE, rationale="test", confidence=1.0, params={})
    state = orch._execute(decision, state, handle_retrieve)
    snap = export_metrics(orch)
    # Check keys and types
    assert "dense_latency_ms" in snap
    assert "dense_docs" in snap
    assert "dense_avg_score" in snap
    assert "vector_cached" in snap
    assert isinstance(snap["dense_latency_ms"], (int, float))
    assert isinstance(snap["dense_docs"], int)
    assert isinstance(snap["dense_avg_score"], (int, float))
    assert snap["vector_cached"] in (0, 1)
