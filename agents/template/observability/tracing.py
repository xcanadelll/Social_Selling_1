from __future__ import annotations
import time
from contextlib import contextmanager

try:
    import structlog
    logger = structlog.get_logger()
except ImportError:  # fallback
    class _Logger:
        def info(self, *a, **kw): print(*a, kw)
        def warning(self, *a, **kw): print(*a, kw)
        def error(self, *a, **kw): print(*a, kw)
    logger = _Logger()

@contextmanager
def span(name: str, **fields):
    start = time.time()
    logger.info("span.start", name=name, **fields)
    try:
        yield
    except Exception as e:  # noqa
        logger.error("span.error", name=name, error=str(e))
        raise
    finally:
        dur = (time.time() - start) * 1000
        logger.info("span.end", name=name, ms=f"{dur:.2f}")
