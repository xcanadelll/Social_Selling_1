from __future__ import annotations
"""Structured logging utilities (optional)."""
from typing import Any, Dict
import sys

try:
    import structlog  # type: ignore
except Exception:  # pragma: no cover
    structlog = None  # type: ignore

_configured = False

def configure_logging(json: bool = False, level: int = 20) -> Any:  # 20=INFO
    """Configure structlog if available. Returns logger or None."""
    global _configured
    if not structlog or _configured:
        return None if not structlog else structlog.get_logger("agent")
    processors: list[Any] = [
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.add_log_level,
    ]
    if json:
        processors.append(structlog.processors.JSONRenderer())
    else:
        processors.append(structlog.dev.ConsoleRenderer(colors=False))
    structlog.configure(
        processors=processors,
        wrapper_class=structlog.make_filtering_bound_logger(level),
        logger_factory=structlog.PrintLoggerFactory(file=sys.stdout),
        cache_logger_on_first_use=True,
    )
    _configured = True
    return structlog.get_logger("agent")

def log_step(logger: Any, **fields: Dict[str, Any]) -> None:
    if not logger:
        return
    try:
        logger.info("agent_step", **fields)
    except Exception:
        pass

__all__ = ["configure_logging", "log_step"]
