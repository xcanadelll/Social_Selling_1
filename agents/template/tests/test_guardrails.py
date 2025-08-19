from agents.template.core.domain import Goal, AgentState, AgentPhase, Decision, DecisionType
from agents.template.core.orchestrator import handle_llm
from agents.template.config.settings import get_settings, reset_settings
from agents.template.config.factories import get_guard_chain

def test_guard_chain_basic_flags_template_marker(monkeypatch):
    reset_settings()
    settings = get_settings()
    settings.enable_guardrails = True

    # Fake strategy to force specific output
    class FakeStrategy:
        model_name = "mock-small"
        def run(self, spec):
            return {"text": "Answer with unresolved <<PLACEHOLDER>>", "prompt_tokens": 3, "completion_tokens": 5}
    
    # Monkeypatch factory to return fake strategy
    from agents.template.config import factories
    factories._llm_strategy = FakeStrategy()

    goal = Goal(original_query="test", normalized="test", intent="qa")
    state = AgentState(goal=goal, phase=AgentPhase.ANALYZE)
    decision = Decision(type=DecisionType.LLM, rationale="r", confidence=1.0, params={"mode": "answer"})
    new_state = handle_llm(state, decision)
    assert new_state.guardrails_flagged is True
    assert any(r.get("guard") == "basic" for r in new_state.guardrails_report)
    assert "GUARDRAILS_FLAGGED" in (new_state.last_output or "")
