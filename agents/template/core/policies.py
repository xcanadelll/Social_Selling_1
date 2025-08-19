from __future__ import annotations
from typing import Protocol
from .domain import AgentState, Decision, DecisionType, AgentPhase

AMBIGUITY_THRESHOLD = 0.35
CONFIDENCE_TARGET = 0.78
HUMAN_REVIEW_AMBIGUITY = 0.65

class Policy(Protocol):
    def decide(self, state: AgentState) -> Decision: ...

class DeterministicFirstPolicy:
    def __init__(self, enable_human_review: bool = True):
        self.enable_human_review = enable_human_review

    def decide(self, state: AgentState) -> Decision:
        # Finish condition
        if state.phase == AgentPhase.DONE:
            return Decision(type=DecisionType.FINISH, rationale="Already done", confidence=1.0)

        # If ambiguity high and we have not clarified
        if state.goal.ambiguity_score > AMBIGUITY_THRESHOLD and not state.human_feedback:
            return Decision(type=DecisionType.CLARIFY, rationale="Need clarification due to ambiguity", confidence=0.6)

        if self.enable_human_review and state.goal.ambiguity_score > HUMAN_REVIEW_AMBIGUITY and state.phase != AgentPhase.HUMAN_REVIEW:
            return Decision(type=DecisionType.HUMAN_GATE, rationale="High ambiguity requires human approval", confidence=0.55)

        # Phase routing
        if state.phase == AgentPhase.PLAN:
            return Decision(type=DecisionType.RETRIEVE, rationale="Initial retrieval", confidence=0.7, params={"k": 12})

        if state.phase == AgentPhase.RETRIEVE:
            if not state.retrieved_docs:
                return Decision(type=DecisionType.RETRIEVE, rationale="Retry retrieval no docs", confidence=0.4, params={"k": 8})
            return Decision(type=DecisionType.LLM, rationale="Synthesize answer draft", confidence=0.72, params={"mode": "draft_answer"})

        if state.phase == AgentPhase.ANALYZE:
            return Decision(type=DecisionType.LLM, rationale="Refine answer", confidence=0.75, params={"mode": "refine"})

        if state.phase == AgentPhase.ACT:
            return Decision(type=DecisionType.FINISH, rationale="Nothing to act on; finish", confidence=0.9)

        if state.phase == AgentPhase.HUMAN_REVIEW:
            if state.human_feedback:
                return Decision(type=DecisionType.LLM, rationale="Apply human feedback", confidence=0.8, params={"mode": "refine_with_feedback"})
            return Decision(type=DecisionType.HUMAN_GATE, rationale="Awaiting human feedback", confidence=0.5)

        return Decision(type=DecisionType.FINISH, rationale="Fallback finish", confidence=0.5)
