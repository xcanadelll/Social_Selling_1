from __future__ import annotations
from typing import Callable, Dict, Any, Optional
import time
from .domain import AgentState, AgentPhase, DecisionType, Decision
from .policies import DeterministicFirstPolicy
from ..config.settings import get_settings
from ..config.factories import get_retrieval_pipeline, get_llm_strategy, get_guard_chain
from ..observability.logging import configure_logging, log_step

# Safe trace decorator (LangSmith optional)
try:
    # Newer LangSmith exposes traceable decorator; fall back if unavailable
    from langsmith.run_helpers import traceable as _traceable  # type: ignore

    def safe_trace(name: str):  # consistent signature
        return _traceable(name=name)
except Exception:  # noqa: broad - degrade silently
    try:
        from langsmith import trace as _ls_trace  # type: ignore

        def safe_trace(name: str):  # attempt call style
            try:
                return _ls_trace(name)
            except Exception:
                def _deco(fn):
                    return fn
                return _deco
    except Exception:
        def safe_trace(name: str):  # type: ignore
            def _deco(fn):
                return fn
            return _deco

class Orchestrator:
    def __init__(self, policy=None, max_iterations: int = 12):
        self.policy = policy or DeterministicFirstPolicy()
        self.max_iterations = max_iterations
        self.handlers: Dict[DecisionType, Callable[[AgentState, Decision], AgentState]] = {}
        self.settings = get_settings()
        self._logger = None
        if self.settings.enable_logging:
            self._logger = configure_logging(json=self.settings.log_json)
        self.metrics = {
            "iterations": 0,
            "retrieval_calls": 0,
            "llm_calls": 0,
            "clarify_calls": 0,
            "phase_times_ms": {},
            "start_time": None,
            "end_time": None,
            "retrieved_tokens": 0,
            "generated_tokens": 0,
            "prompt_tokens": 0,
            "guardrails_flagged_count": 0,
        }

    def register(self, decision_type: DecisionType, handler: Callable[[AgentState, Decision], AgentState]):
        self.handlers[decision_type] = handler

    def run(self, state: AgentState) -> AgentState:
        self.metrics["start_time"] = time.time()
        phase_start = time.time()
        iterations = 0
        while iterations < self.max_iterations and state.phase != AgentPhase.DONE:
            decision = self.policy.decide(state)
            state.decisions.append(decision.model_dump())
            handler = self.handlers.get(decision.type)
            if not handler:
                state.phase = AgentPhase.DONE
                break
            if decision.type == DecisionType.RETRIEVE and not self.settings.enable_rag:
                state.phase = AgentPhase.ANALYZE
            elif decision.type == DecisionType.LLM and not self.settings.enable_llm:
                state.last_output = state.last_output or "LLM disabled"
                state.phase = AgentPhase.ACT
            elif decision.type in (DecisionType.CLARIFY, DecisionType.HUMAN_GATE) and not self.settings.enable_hitl:
                state.phase = AgentPhase.PLAN
            else:
                state = self._execute(decision, state, handler)
                if decision.type == DecisionType.RETRIEVE:
                    self.metrics["retrieval_calls"] += 1
                elif decision.type == DecisionType.LLM:
                    self.metrics["llm_calls"] += 1
                elif decision.type == DecisionType.CLARIFY:
                    self.metrics["clarify_calls"] += 1
            iterations += 1
            self.metrics["iterations"] = iterations
            now = time.time()
            self.metrics["phase_times_ms"].setdefault(str(state.phase), 0.0)
            self.metrics["phase_times_ms"][str(state.phase)] += (now - phase_start) * 1000
            phase_start = now
        state.phase = AgentPhase.DONE
        self.metrics["end_time"] = time.time()
        self._finalize_metrics(state)
        return state

    @safe_trace("agent.step")
    def _execute(self, decision: Decision, state: AgentState, handler: Callable[[AgentState, Decision], AgentState]) -> AgentState:
        start = time.time()
        try:
            new_state = handler(state, decision)
            # sync token counters into metrics for live tracking
            self.metrics["retrieved_tokens"] = getattr(new_state, "tokens_retrieved", 0)
            self.metrics["generated_tokens"] = getattr(new_state, "tokens_generated", 0)
            self.metrics["prompt_tokens"] = getattr(new_state, "tokens_prompt", 0)
            # merge any pending dense retrieval stats
            pending = getattr(new_state, "_pending_dense_stats", None)
            if isinstance(pending, dict):
                for k, v in pending.items():
                    self.metrics[k] = v
                try:
                    delattr(new_state, "_pending_dense_stats")
                except Exception:
                    pass
            # guardrails flagged increment
            if getattr(new_state, "_guardrails_flagged_increment", False):
                self.metrics["guardrails_flagged_count"] = self.metrics.get("guardrails_flagged_count", 0) + 1
                try:
                    delattr(new_state, "_guardrails_flagged_increment")
                except Exception:
                    pass
            # fusion stats
            fusion = getattr(new_state, "_pending_fusion_stats", None)
            if isinstance(fusion, dict):
                for k, v in fusion.items():
                    self.metrics[k] = v
                try:
                    delattr(new_state, "_pending_fusion_stats")
                except Exception:
                    pass
            return new_state
        finally:
            elapsed = (time.time() - start) * 1000
            if self._logger:
                log_step(self._logger, decision=str(decision.type), phase=str(state.phase), ms=round(elapsed,1))
            else:
                print(f"[STEP] decision={decision.type} phase={state.phase} ms={elapsed:.1f}")

    def _finalize_metrics(self, state: AgentState) -> None:
        """Finalize run metrics, computing derived timing and cost."""
        total_ms: Optional[float] = None
        if self.metrics.get("start_time") and self.metrics.get("end_time"):
            total_ms = (self.metrics["end_time"] - self.metrics["start_time"]) * 1000

        # Sync counters from state
        self.metrics["retrieved_tokens"] = state.tokens_retrieved
        self.metrics["generated_tokens"] = state.tokens_generated
        self.metrics["prompt_tokens"] = state.tokens_prompt

        # Pricing map (USD per 1K tokens) -> per-token rates
        try:
            from ..llm.pricing import get_pricing
            model_name = getattr(self.settings, "llm_model", "gpt-4o-mini")
            pricing = get_pricing(model_name)
            prompt_rate = pricing.get("prompt", 0.50) / 1000.0
            completion_rate = pricing.get("completion", 1.50) / 1000.0
        except Exception:
            prompt_rate = 0.50 / 1000.0
            completion_rate = 1.50 / 1000.0

        state.cost_prompt_usd = state.tokens_prompt * prompt_rate
        state.cost_completion_usd = state.tokens_generated * completion_rate
        state.cost_total_usd = state.cost_prompt_usd + state.cost_completion_usd
        self.metrics["cost_prompt_usd"] = state.cost_prompt_usd
        self.metrics["cost_completion_usd"] = state.cost_completion_usd
        self.metrics["cost_total_usd"] = state.cost_total_usd

        summary = {k: v for k, v in self.metrics.items() if k not in {"start_time", "end_time"}}
        if state.chosen_model:
            summary["chosen_model"] = state.chosen_model
            self.metrics["chosen_model"] = state.chosen_model
        if getattr(state, "model_selection_rationale", None):
            summary["model_selection_rationale"] = state.model_selection_rationale
            self.metrics["model_selection_rationale"] = state.model_selection_rationale
        summary["total_time_ms"] = total_ms
        state.metrics_summary = summary

"""Handlers con factories y flags"""

def handle_retrieve(state: AgentState, decision: Decision) -> AgentState:
    from ..retrieval.pipeline import RetrievalQuery
    from ..utils.tokens import estimate_tokens
    pipeline = get_retrieval_pipeline()
    rq = RetrievalQuery(query_text=state.goal.normalized)
    compressed = pipeline.run(rq)
    # Capture dense retrieval stats into orchestrator metrics if available
    try:
        dense = getattr(pipeline, "dense", None)
        if dense and hasattr(dense, "last_stats"):
            from .orchestrator import Orchestrator  # type: ignore  # local import to avoid cycle in type checking
            # We can't access orchestrator instance directly here; metrics injection happens via state interim store
            # so stash stats on state for orchestrator _execute to pick up (lightweight approach)
            setattr(state, "_pending_dense_stats", getattr(dense, "last_stats"))
        # fusion stats
        if hasattr(pipeline, "last_fusion_stats") and pipeline.last_fusion_stats:
            setattr(state, "_pending_fusion_stats", pipeline.last_fusion_stats)
    except Exception:
        pass
    state.context_window = compressed.merged_text
    state.last_output = f"Context tokens ~{compressed.token_estimate}"
    # simulate retrieved docs list with citations
    if compressed.citations:
        state.retrieved_docs = compressed.citations  # lightweight provenance
    # use compressor token estimate directly (avoids double heuristics)
    state.tokens_retrieved += int(compressed.token_estimate)
    # Transition directly to ANALYZE after retrieval
    state.phase = AgentPhase.ANALYZE
    return state

def handle_llm(state: AgentState, decision: Decision) -> AgentState:
    strategy = get_llm_strategy()
    mode = decision.params.get("mode") or "answer"
    # dynamic model selection
    try:
        from ..llm.selection import choose_model
        settings = get_settings()
        chosen_model, reason = choose_model(state.goal.original_query, state.context_window, mode, state.goal.ambiguity_score)
    except Exception as e:  # fallback
        chosen_model, reason = getattr(get_settings(), "llm_model", "gpt-4o-mini"), f"selection_error:{e}"
    state.chosen_model = chosen_model
    state.model_selection_rationale = reason
    from ..llm.strategy import LLMCallSpec
    spec = LLMCallSpec(
        mode=mode,
        prompt_template="Answer briefly: {{question}}",
        variables={"question": state.goal.original_query, "_model": state.chosen_model or ""},
    )
    if strategy is None:
        # simulate mock generation path for observability consistency
        from ..utils.tokens import encode_and_count
        prompt = spec.prompt_template.replace("{{question}}", state.goal.original_query)
        mock_text = f"[LLM DISABLED MOCK OUTPUT mode={mode}] {state.goal.original_query[:60]}"
        prompt_tokens = encode_and_count(prompt, "gpt-4o-mini")
        completion_tokens = encode_and_count(mock_text, "gpt-4o-mini")
        state.tokens_prompt += prompt_tokens
        state.last_output = mock_text
        state.tokens_generated += completion_tokens
    else:
        try:
            # override strategy model if different
            if hasattr(strategy, "model_name") and state.chosen_model and strategy.model_name != state.chosen_model:
                strategy.model_name = state.chosen_model
            result = strategy.run(spec)
            state.last_output = result.get("text", "")
            # accumulate prompt + completion tokens if provided
            state.tokens_prompt += result.get("prompt_tokens", 0)
            state.tokens_generated += result.get("completion_tokens", 0)
        except Exception as e:
            state.last_output = f"LLM error: {e}"  # degrade gracefully
    # Guardrails (post-generation) if enabled
    guard_chain = get_guard_chain()
    if guard_chain:
        guards_report = []
        for guard in guard_chain:
            try:
                report = guard(state.last_output or "", state.context_window or "")
                if report:
                    guards_report.append(report)
            except Exception as ge:  # swallow guard failures
                guards_report.append({"guard_error": str(ge)})
        state.guardrails_report = guards_report  # attach raw reports
        # simple flag aggregation
        flagged = any(r.get("flagged") for r in guards_report if isinstance(r, dict))
        state.guardrails_flagged = flagged
        if flagged:
            state.last_output = (state.last_output or "") + "\n[GUARDRAILS_FLAGGED]"
            # metric increment deferred: orchestrator _execute merges via state marker
            setattr(state, "_guardrails_flagged_increment", True)
    # Phase transition heuristic
    if mode in ("draft_answer", "answer"):
        state.phase = AgentPhase.ANALYZE if mode == "draft_answer" else AgentPhase.ACT
    elif mode.startswith("refine"):
        state.phase = AgentPhase.ACT
    else:
        state.phase = AgentPhase.ACT
    return state

def handle_clarify(state: AgentState, decision: Decision) -> AgentState:
    # Simulate human clarification (auto) to avoid infinite loop in example
    if not state.human_feedback:
        state.human_feedback = "auto-confirm"
        # Lower ambiguity so policy proceeds
        state.goal.ambiguity_score = 0.0
    state.phase = AgentPhase.PLAN
    state.last_output = "Clarification captured"
    return state

def handle_human_gate(state: AgentState, decision: Decision) -> AgentState:
    state.phase = AgentPhase.HUMAN_REVIEW
    state.last_output = "Awaiting human feedback"
    return state

def handle_finish(state: AgentState, decision: Decision) -> AgentState:
    state.phase = AgentPhase.DONE
    state.last_output = state.last_output or "Finished"
    return state

__all__ = [
    "Orchestrator",
    "handle_retrieve",
    "handle_llm",
    "handle_clarify",
    "handle_human_gate",
    "handle_finish",
]
