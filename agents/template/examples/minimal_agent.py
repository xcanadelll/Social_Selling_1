"""
Minimal Agent Example for Template
"""
from agents.template.core.orchestrator import Orchestrator
from agents.template.core.domain import AgentState
from agents.template.config.settings import get_settings

def main():
    settings = get_settings(profile="minimal")
    state = AgentState(goal="Say hello world")
    orchestrator = Orchestrator(settings=settings)
    result = orchestrator.run(state)
    print("Result:", result)

if __name__ == "__main__":
    main()
