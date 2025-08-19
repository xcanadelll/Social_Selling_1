from __future__ import annotations
from enum import Enum
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field

class AgentPhase(str, Enum):
    PLAN = "PLAN"
    RETRIEVE = "RETRIEVE"
    ANALYZE = "ANALYZE"
    ACT = "ACT"
    REFINE = "REFINE"
    HUMAN_REVIEW = "HUMAN_REVIEW"
    DONE = "DONE"

class Provenance(BaseModel):
    doc_id: str
    source: str
    score: float
    span: Optional[str] = None

class Artifact(BaseModel):
    id: str
    type: str
    content: Any
    metadata: Dict[str, Any] = Field(default_factory=dict)

class Goal(BaseModel):
    original_query: str
    normalized: str
    intent: str
    targets: List[str] = Field(default_factory=list)
    ambiguity_score: float = 0.0

class MemoryReference(BaseModel):
    key: str
    relevance: float

class AgentState(BaseModel):
    goal: Goal
    phase: AgentPhase = AgentPhase.PLAN
    step: int = 0
    context_window: str = ""
    retrieved_docs: List[Dict[str, Any]] = Field(default_factory=list)
    artifacts: List[Artifact] = Field(default_factory=list)
    memory_refs: List[MemoryReference] = Field(default_factory=list)
    last_output: Optional[str] = None
    human_feedback: Optional[str] = None
    decisions: List[Dict[str, Any]] = Field(default_factory=list)
    # Guardrails outputs
    guardrails_report: List[Dict[str, Any]] = Field(default_factory=list)
    guardrails_flagged: bool = False
    # Metrics snapshot (final) — filled by orchestrator at end
    metrics_summary: Dict[str, Any] = Field(default_factory=dict)
    chosen_model: Optional[str] = None  # actual model used (dynamic selection)
    model_selection_rationale: Optional[str] = None  # heuristic explanation
    tokens_retrieved: int = 0
    tokens_generated: int = 0
    tokens_prompt: int = 0
    # Cost estimation (USD) fields
    cost_prompt_usd: float = 0.0
    cost_completion_usd: float = 0.0
    cost_total_usd: float = 0.0

class DecisionType(str, Enum):
    TOOL = "TOOL"
    RETRIEVE = "RETRIEVE"
    LLM = "LLM"
    CLARIFY = "CLARIFY"
    HUMAN_GATE = "HUMAN_GATE"
    FINISH = "FINISH"

class Decision(BaseModel):
    type: DecisionType
    rationale: str
    confidence: float
    params: Dict[str, Any] = Field(default_factory=dict)

