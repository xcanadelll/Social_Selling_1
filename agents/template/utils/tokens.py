from __future__ import annotations
import math
from typing import Optional

# Very lightweight heuristic: average 4 chars per token English-like text.
# Provide fallback and allow override if tiktoken installed later.

def estimate_tokens(text: str) -> int:
    if not text:
        return 0
    # crude heuristic
    return max(1, math.ceil(len(text) / 4))

try:  # optional integration
    import tiktoken  # type: ignore
except Exception:  # noqa: broad
    tiktoken = None  # type: ignore


def encode_and_count(text: str, model: str = "gpt-4o-mini") -> int:
    if not tiktoken:
        return estimate_tokens(text)
    try:
        enc = tiktoken.encoding_for_model(model)
    except Exception:
        enc = tiktoken.get_encoding("cl100k_base")  # type: ignore
    return len(enc.encode(text))

__all__ = ["estimate_tokens", "encode_and_count"]
