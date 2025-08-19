from agents.template.core.domain import Goal, AgentState
from agents.template.core.policies import DeterministicFirstPolicy, DecisionType

def test_policy_initial_retrieval():
    goal = Goal(original_query="Q", normalized="q", intent="qa", targets=[], ambiguity_score=0.1)
    state = AgentState(goal=goal)
    policy = DeterministicFirstPolicy(enable_human_review=True)
    decision = policy.decide(state)
    assert decision.type == DecisionType.RETRIEVE
