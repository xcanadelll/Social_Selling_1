from __future__ import annotations
import os
from agents.template.core.domain import Goal, AgentState, DecisionType
from agents.template.core.orchestrator import Orchestrator, handle_retrieve, handle_llm, handle_clarify, handle_human_gate, handle_finish
from agents.template.config.settings import get_settings, reset_settings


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
    st = build_state("Test question")
    final_state = orch.run(st)
    return final_state, orch


def test_minimal_profile_retrieval_disabled():
    os.environ['AGENT_PROFILE'] = 'minimal'
    reset_settings()
    settings = get_settings()
    final_state, orch = run_agent()
    assert settings.enable_rag is False
    assert orch.metrics['retrieval_calls'] == 0


def test_rag_profile_retrieval_enabled():
    os.environ['AGENT_PROFILE'] = 'rag'
    reset_settings()
    settings = get_settings()
    final_state, orch = run_agent()
    assert settings.enable_rag is True
    assert orch.metrics['retrieval_calls'] > 0
    # Ensure retrieval produced token estimates (observability completeness)
    assert orch.metrics.get('retrieved_tokens', 0) > 0
    # Generated tokens should be simulated even without real API key
    assert orch.metrics.get('generated_tokens', 0) > 0
