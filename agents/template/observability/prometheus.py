from __future__ import annotations
"""Prometheus exporter (optional).

Provides a function to start a simple HTTP server exposing orchestrator metrics.
Requires prometheus_client if installed.
"""
from typing import Optional
import threading

try:
    from prometheus_client import Gauge, CollectorRegistry, generate_latest, CONTENT_TYPE_LATEST
    from wsgiref.simple_server import make_server
except Exception:  # pragma: no cover
    Gauge = None  # type: ignore

_METRIC_GAUGES = {}
_registry = None

CORE_FIELDS = [
    "iterations","retrieval_calls","llm_calls","clarify_calls",
    "retrieved_tokens","generated_tokens","prompt_tokens",
    "cost_prompt_usd","cost_completion_usd","cost_total_usd",
    "guardrails_flagged_count","dense_latency_ms","dense_docs","dense_avg_score","vector_cached"
]

def _init_registry():
    global _registry
    from prometheus_client import CollectorRegistry
    _registry = CollectorRegistry()
    return _registry

def _get_registry():
    return _registry or _init_registry()

def _get_gauge(name: str, help_text: str):
    if name in _METRIC_GAUGES:
        return _METRIC_GAUGES[name]
    from prometheus_client import Gauge
    g = Gauge(name, help_text, registry=_get_registry())
    _METRIC_GAUGES[name] = g
    return g

def push_metrics(snapshot: dict) -> None:
    if not Gauge:
        return
    for k in CORE_FIELDS:
        if k in snapshot and isinstance(snapshot[k], (int,float)) and snapshot[k] is not None:
            g = _get_gauge(k, f"Agent metric {k}")
            g.set(snapshot[k])

class _MetricsApp:
    def __init__(self, orchestrator_supplier):
        self._orch_supplier = orchestrator_supplier
    def __call__(self, environ, start_response):  # WSGI
        if environ.get('PATH_INFO','') == '/metrics':
            from agents.template.observability.metrics import export_metrics
            orch = self._orch_supplier()
            snap = export_metrics(orch) if orch else {}
            push_metrics(snap)
            from prometheus_client import generate_latest, CONTENT_TYPE_LATEST
            data = generate_latest(_get_registry())
            start_response('200 OK', [('Content-Type', CONTENT_TYPE_LATEST)])
            return [data]
        start_response('404 Not Found', [('Content-Type','text/plain')])
        return [b'Not Found']

def start_metrics_server(orchestrator_supplier, host: str='0.0.0.0', port: int=8009) -> Optional[threading.Thread]:
    if not Gauge:
        return None
    app = _MetricsApp(orchestrator_supplier)
    server = make_server(host, port, app)
    th = threading.Thread(target=server.serve_forever, daemon=True)
    th.start()
    return th

__all__ = ["start_metrics_server","push_metrics"]
