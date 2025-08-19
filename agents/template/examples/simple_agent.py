from __future__ import annotations
from ..core.domain import Goal, AgentState, DecisionType
from ..config.settings import get_settings, AgentSettings
from ..core.orchestrator import (
    Orchestrator,
    handle_retrieve,
    handle_llm,
    handle_clarify,
    handle_human_gate,
    handle_finish,
)

# Register handlers
orch = Orchestrator()
orch.register(DecisionType.RETRIEVE, handle_retrieve)
orch.register(DecisionType.LLM, handle_llm)
orch.register(DecisionType.CLARIFY, handle_clarify)
orch.register(DecisionType.HUMAN_GATE, handle_human_gate)
orch.register(DecisionType.FINISH, handle_finish)

def build_initial_state(query: str) -> AgentState:
    # Set low ambiguity so we progress beyond clarify in demo
    goal = Goal(original_query=query, normalized=query.lower(), intent="qa", targets=[], ambiguity_score=0.05)
    return AgentState(goal=goal)

if __name__ == "__main__":
    settings = get_settings()
    # structured logging setup
    if getattr(settings, 'enable_logging', False):
        try:
            from ..observability.logging import configure_logging
            configure_logging(json=getattr(settings, 'log_json', False))
        except Exception as e:  # pragma: no cover
            print("[LOGGING] setup failed:", e)
    print("[PROFILE] profile=", settings.profile, "flags=", {
        k: getattr(settings, k) for k in [
            'enable_rag','enable_rerank','enable_compression','enable_llm','enable_hitl','enable_memory','enable_guardrails'
        ]
    })
    state = build_initial_state("Explain RAG 2.0 briefly")
    final_state = orch.run(state)
    print("Final output:", final_state.last_output)
    print("Decisions:")
    for d in final_state.decisions:
        print(" -", d["type"], d["rationale"])  # type: ignore
    # Mostrar métricas si existen
    if hasattr(orch, 'metrics'):
        print("Metrics:", orch.metrics)
