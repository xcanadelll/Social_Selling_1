from __future__ import annotations
from typing import Dict, Any, List
import re

# --- Utility helpers ---
_EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
_PHONE_RE = re.compile(r"\b(?:\+?\d[\s-]?){7,}\b")
_CC_RE = re.compile(r"\b(?:\d[ -]*?){13,16}\b")
_LEAK_MARKERS = ["API_KEY", "SECRET", "INTERNAL_USE_ONLY", "<<INTERNAL>>"]
_LENGTH_LIMIT_CHARS = 5000  # conservative default

def basic_guard(output: str, context: str) -> Dict[str, Any]:
    flagged = False
    reasons: List[str] = []
    if "<<" in output and ">>" in output:
        flagged = True
        reasons.append("unresolved_template_markers")
    return {"flagged": flagged, "reasons": reasons, "guard": "basic"}

def guard_empty_output(output: str, context: str) -> Dict[str, Any]:
    empty = (output.strip() == "")
    return {"flagged": empty, "reasons": ["empty_output"] if empty else [], "guard": "empty"}

def guard_length(output: str, context: str) -> Dict[str, Any]:
    flagged = len(output) > _LENGTH_LIMIT_CHARS
    return {"flagged": flagged, "reasons": [f"length_exceeds_{_LENGTH_LIMIT_CHARS}"] if flagged else [], "chars": len(output), "guard": "length"}

def guard_pii_simple(output: str, context: str) -> Dict[str, Any]:
    reasons: List[str] = []
    if _EMAIL_RE.search(output):
        reasons.append("email_detected")
    if _PHONE_RE.search(output):
        reasons.append("phone_detected")
    if _CC_RE.search(output):
        reasons.append("card_like_number")
    return {"flagged": bool(reasons), "reasons": reasons, "guard": "pii_simple"}

def guard_leakage(output: str, context: str) -> Dict[str, Any]:
    reasons = [f"leak_marker:{m}" for m in _LEAK_MARKERS if m in output]
    return {"flagged": bool(reasons), "reasons": reasons, "guard": "leakage"}

__all__ = [
    "basic_guard",
    "guard_empty_output",
    "guard_length",
    "guard_pii_simple",
    "guard_leakage",
]
