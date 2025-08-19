"""
Test básico para el agente mínimo
"""
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..')))
from agents.template.core.orchestrator import Orchestrator
from agents.template.core.domain import AgentState
from agents.template.config.settings import get_settings

def test_minimal_agent():
    import os
    os.environ["AGENT_PROFILE"] = "minimal"
    from agents.template.core.domain import Goal
    goal = Goal(
        original_query="Say hello world",
        normalized="say hello world",
        intent="greet",
        targets=[],
        ambiguity_score=0.0
    )
    state = AgentState(goal=goal)
    orchestrator = Orchestrator()
    result = orchestrator.run(state)
    assert result is not None
    assert "hello" in str(result).lower()
