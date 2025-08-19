from __future__ import annotations
import os
os.environ['AGENT_PROFILE'] = 'minimal'
from ..core.domain import Goal, AgentState, DecisionType  # noqa: E402
from ..core.orchestrator import (
    Orchestrator,
    handle_retrieve,
    handle_llm,
    handle_clarify,
    handle_human_gate,
    handle_finish,
)
from ..config.settings import get_settings

orch = Orchestrator()
orch.register(DecisionType.RETRIEVE, handle_retrieve)
orch.register(DecisionType.LLM, handle_llm)
orch.register(DecisionType.CLARIFY, handle_clarify)
orch.register(DecisionType.HUMAN_GATE, handle_human_gate)
orch.register(DecisionType.FINISH, handle_finish)

def build_initial_state(query: str) -> AgentState:
    goal = Goal(original_query=query, normalized=query.lower(), intent="qa", targets=[], ambiguity_score=0.05)
    return AgentState(goal=goal)

if __name__ == '__main__':
    settings = get_settings()
    print('[PROFILE]', settings.profile, 'RAG enabled?', settings.enable_rag, 'LLM enabled?', settings.enable_llm)
    state = build_initial_state('What is RAG?')
    final_state = orch.run(state)
    print('Final output:', final_state.last_output)
    print('Decisions:')
    for d in final_state.decisions:
        print(' -', d['type'], d['rationale'])
    if hasattr(orch, 'metrics'):
        print('Metrics:', orch.metrics)
