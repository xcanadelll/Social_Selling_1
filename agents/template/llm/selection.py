from __future__ import annotations
"""Dynamic model selection heuristics.

Strategy (simple heuristic):
- If dynamic disabled -> return configured base model.
- Estimate prompt + context token budget; if > long_threshold -> pick cheaper long-context model (gpt-4o-mini).
- If ambiguity high or refinement mode -> pick higher quality (gpt-4o) unless budget risk.
- Respect soft per-run cost budget by projecting cost using pricing map.

Future extensions:
- Latency stats, accuracy scores, rolling cost window.
"""
from typing import Tuple
from ..config.settings import get_settings
from .pricing import get_pricing
from ..utils.tokens import estimate_tokens

# Candidate tiers (could be externalized)
PRIMARY = "gpt-4o-mini"
PREMIUM = "gpt-4o"
FALLBACK_CHEAP = "mock-small"  # placeholder local / lightweight

LONG_PROMPT_THRESHOLD = 1800  # tokens heuristic
HIGH_AMBIGUITY = 0.4


def project_cost(prompt_tokens: int, completion_tokens: int, model: str) -> float:
    pricing = get_pricing(model)
    return (prompt_tokens / 1000.0) * pricing.get("prompt", 0.5) + (completion_tokens / 1000.0) * pricing.get("completion", 1.5)


def choose_model(goal_text: str, context: str, mode: str, ambiguity: float, expected_completion_tokens: int = 256) -> Tuple[str, str]:
    """Return (model_name, rationale)."""
    settings = get_settings()
    base = settings.llm_model
    if not settings.dynamic_model_selection:
        return base, "dynamic_disabled"

    ctx_tokens = estimate_tokens(context)
    prompt_tokens = estimate_tokens(goal_text) + ctx_tokens + 20  # template overhead

    # Start with primary as default
    chosen = base or PRIMARY
    rationale_parts = []

    # If long context: prefer cheaper mini model
    if prompt_tokens > LONG_PROMPT_THRESHOLD:
        chosen = PRIMARY
        rationale_parts.append(f"long_prompt>{LONG_PROMPT_THRESHOLD}")

    # If high ambiguity or refine mode: consider premium
    if (ambiguity > HIGH_AMBIGUITY or mode.startswith("refine")) and prompt_tokens < LONG_PROMPT_THRESHOLD * 1.2:
        # project premium cost
        premium_cost = project_cost(prompt_tokens, expected_completion_tokens, PREMIUM)
        if premium_cost <= settings.llm_cost_budget_usd * 0.8:  # within 80% budget
            chosen = PREMIUM
            rationale_parts.append("premium_for_accuracy")
        else:
            rationale_parts.append("premium_over_budget")

    # Project cost for chosen; if bust budget by >120%, fallback cheap
    projected = project_cost(prompt_tokens, expected_completion_tokens, chosen)
    if projected > settings.llm_cost_budget_usd * 1.2:
        rationale_parts.append("cost_too_high_fallback")
        chosen = PRIMARY if chosen != PRIMARY else FALLBACK_CHEAP

    if not rationale_parts:
        rationale_parts.append("baseline")

    return chosen, ";".join(rationale_parts)

__all__ = ["choose_model"]
