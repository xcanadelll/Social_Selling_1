from agents.template.core.domain import Goal, AgentState, DecisionType
from agents.template.core.orchestrator import Orchestrator, handle_retrieve, handle_llm, handle_finish, handle_clarify, handle_human_gate
from agents.template.config.settings import reset_settings, get_settings
from agents.template.observability.metrics import export_metrics


def build_state(q: str, ambiguity: float = 0.1):
    goal = Goal(original_query=q, normalized=q.lower(), intent="qa", ambiguity_score=ambiguity, targets=[])
    return AgentState(goal=goal)


def run_once(question: str):
    orch = Orchestrator()
    orch.register(DecisionType.RETRIEVE, handle_retrieve)
    orch.register(DecisionType.LLM, handle_llm)
    orch.register(DecisionType.FINISH, handle_finish)
    orch.register(DecisionType.CLARIFY, handle_clarify)
    orch.register(DecisionType.HUMAN_GATE, handle_human_gate)
    st = build_state(question)
    final_state = orch.run(st)
    return final_state, orch


def test_dynamic_selection_flag_off_uses_base_model():
    reset_settings()
    settings = get_settings()
    settings.dynamic_model_selection = False
    state, orch = run_once("Short Q")
    # chosen_model may be None when disabled
    snap = export_metrics(orch)
    assert 'chosen_model' not in snap or snap['chosen_model'] == settings.llm_model


def test_dynamic_selection_flag_on_sets_chosen_model():
    reset_settings()
    settings = get_settings()
    settings.dynamic_model_selection = True
    state, orch = run_once("Explain retrieval augmented generation and its advanced pipeline components succinctly")
    snap = export_metrics(orch)
    assert 'chosen_model' in snap
    # chosen model should be a non-empty string if present
    if 'chosen_model' in snap:
        assert isinstance(snap['chosen_model'], str) and len(snap['chosen_model']) > 0
