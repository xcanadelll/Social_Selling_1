from agents.template.core.domain import Goal, AgentState, DecisionType
from agents.template.core.orchestrator import Orchestrator, handle_retrieve, handle_llm, handle_clarify, handle_human_gate, handle_finish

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
    st = build_state("Cost test")
    final_state = orch.run(st)
    return final_state, orch

def test_cost_fields_present():
    final_state, _ = run_agent()
    ms = final_state.metrics_summary
    assert 'cost_prompt_usd' in ms
    assert 'cost_completion_usd' in ms
    assert 'cost_total_usd' in ms
    assert ms['cost_total_usd'] >= 0
    # prompt tokens should be tracked (>=0) and reflected in cost (which may be zero if prompt=0)
    assert 'prompt_tokens' in ms or final_state.tokens_prompt >= 0
