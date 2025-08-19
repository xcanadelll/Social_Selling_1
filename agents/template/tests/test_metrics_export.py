from agents.template.core.domain import Goal, AgentState, DecisionType
from agents.template.core.orchestrator import Orchestrator, handle_retrieve, handle_llm, handle_clarify, handle_human_gate, handle_finish
from agents.template.observability.metrics import export_metrics

def build_state(q: str):
    goal = Goal(original_query=q, normalized=q.lower(), intent="qa", targets=[], ambiguity_score=0.05)
    return AgentState(goal=goal)

def run_agent():
    orch = Orchestrator()
    orch.register(DecisionType.RETRIEVE, handle_retrieve)
    orch.register(DecisionType.LLM, handle_llm)
    orch.register(DecisionType.CLARIFY, handle_clarify)
    orch.register(DecisionType.HUMAN_GATE, handle_human_gate)
    orch.register(DecisionType.FINISH, handle_finish)
    st = build_state("Export test question")
    final_state = orch.run(st)
    return final_state, orch

def test_export_metrics_contains_core_fields():
    _, orch = run_agent()
    snap = export_metrics(orch)
    # expected minimal keys
    for k in [
        "iterations","retrieval_calls","llm_calls",
        "retrieved_tokens","generated_tokens","prompt_tokens",
        "cost_prompt_usd","cost_completion_usd","cost_total_usd",
        "total_time_ms"
    ]:
        assert k in snap
    assert snap["retrieval_calls"] >= 0
    assert snap["iterations"] >= 1
    assert snap["total_time_ms"] >= 0
