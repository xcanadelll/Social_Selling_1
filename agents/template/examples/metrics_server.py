from agents.template.core.orchestrator import Orchestrator, handle_retrieve, handle_llm, handle_finish
from agents.template.core.domain import Goal, AgentState, DecisionType
from agents.template.observability.metrics import export_metrics
from agents.template.observability.prometheus import start_metrics_server
from agents.template.config.settings import get_settings

# Build orchestrator
orch = Orchestrator()
orch.register(DecisionType.RETRIEVE, handle_retrieve)
orch.register(DecisionType.LLM, handle_llm)
orch.register(DecisionType.FINISH, handle_finish)

# Start metrics server if enabled
auto_settings = get_settings()
if auto_settings.enable_metrics_server:
    start_metrics_server(lambda: orch, port=8010)
    print("[metrics] Prometheus exporter running on :8010/metrics")
else:
    print("[metrics] enable_metrics_server flag is false (no server started)")

# Minimal run loop for demonstration
questions = [
    "What is retrieval augmented generation?",
    "Explain guardrails briefly",
]
for q in questions:
    state = AgentState(goal=Goal(original_query=q, normalized=q.lower(), intent="qa"))
    orch.run(state)

print("Snapshot:", export_metrics(orch))
