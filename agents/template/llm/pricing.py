from __future__ import annotations
from typing import Dict, Any

# Pricing expressed as USD per 1K tokens (prompt/completion)
# Values are placeholders; replace with real vendor pricing.
MODEL_PRICING: Dict[str, Dict[str, float]] = {
    "gpt-4o-mini": {"prompt": 0.50, "completion": 1.50},  # $0.50 / $1.50 per 1K
    "gpt-4o": {"prompt": 5.00, "completion": 15.00},      # example higher tier
    "mock-small": {"prompt": 0.10, "completion": 0.10},   # symmetric mock pricing
}

DEFAULT_PRICING = {"prompt": 0.50, "completion": 1.50}

def get_pricing(model_name: str) -> Dict[str, float]:
    return MODEL_PRICING.get(model_name, DEFAULT_PRICING)

__all__ = ["get_pricing", "MODEL_PRICING"]
