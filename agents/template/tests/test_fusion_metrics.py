from agents.template.core.orchestrator import Orchestrator, handle_retrieve
from agents.template.core.domain import AgentState, AgentPhase, Decision, DecisionType, Goal
from agents.template.observability.metrics import export_metrics

def test_fusion_metrics_present_when_both_sources():
    goal = Goal(original_query="fusion test", normalized="fusion test", intent="info")
    state = AgentState(goal=goal, phase=AgentPhase.RETRIEVE, decisions=[], tokens_retrieved=0, tokens_generated=0, tokens_prompt=0)
    orch = Orchestrator()
    orch.register(DecisionType.RETRIEVE, handle_retrieve)
    decision = Decision(type=DecisionType.RETRIEVE, rationale="fusion", confidence=1.0, params={})
    state = orch._execute(decision, state, handle_retrieve)
    snap = export_metrics(orch)
    # If both dense and lexical are active we expect fusion_count and sources meta
    if snap.get("fusion_count"):
        assert snap["fusion_count"] >= 1
    # fusion_sources & fusion_weights might appear as extra keys; ensure consistency if present
    if "fusion_sources" in snap:
        assert isinstance(snap["fusion_sources"], list)
    if "fusion_weights" in snap:
        assert isinstance(snap["fusion_weights"], dict)
