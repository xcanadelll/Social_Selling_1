from __future__ import annotations
from pydantic_settings import BaseSettings
from functools import lru_cache
from typing import Literal

class AgentSettings(BaseSettings):
    # Feature toggles
    enable_rag: bool = True
    enable_rerank: bool = True
    enable_compression: bool = True
    enable_llm: bool = True
    enable_hitl: bool = True
    enable_memory: bool = True
    enable_guardrails: bool = True
    enable_graph: bool = False
    enable_tracing: bool = True
    enable_eval: bool = False
    enable_logging: bool = True  # structured logging (structlog) toggle
    log_json: bool = False  # if True, use JSON renderer for structlog
    enable_vector_cache: bool = True  # ANN / vector store in-memory
    enable_vector_persist: bool = False  # persist vector store to disk
    vector_store_path: str = "data/vector_store"  # base path for persistence
    enable_metrics_server: bool = False  # optional Prometheus exporter

    # Hybrid retrieval weighting (dense vs lexical) for fusion
    hybrid_dense_weight: float = 0.6
    hybrid_lex_weight: float = 0.4

    # Profile name (overrides individual flags if recognized)
    profile: Literal['minimal','rag','full_enterprise'] | None = None

    # LLM settings
    llm_model: str = "gpt-4o-mini"
    llm_max_tokens: int = 1024
    # Dynamic model selection & budgeting
    dynamic_model_selection: bool = False
    llm_cost_budget_usd: float = 0.50  # soft per-run budget guidance

    class Config:
        env_prefix = "AGENT_"
        case_sensitive = False

    def apply_profile(self) -> None:
        if not self.profile:
            return
        if self.profile == 'minimal':
            self.enable_rag = False
            self.enable_rerank = False
            self.enable_compression = False
            self.enable_hitl = False
            self.enable_memory = False
            self.enable_guardrails = False
            self.enable_tracing = True
        elif self.profile == 'rag':
            self.enable_rag = True
            self.enable_rerank = True
            self.enable_compression = True
            self.enable_hitl = False
            self.enable_memory = True
            self.enable_guardrails = False
            self.enable_tracing = True
            self.enable_logging = True
        elif self.profile == 'full_enterprise':
            self.enable_rag = True
            self.enable_rerank = True
            self.enable_compression = True
            self.enable_hitl = True
            self.enable_memory = True
            self.enable_guardrails = True
            self.enable_tracing = True
            self.enable_eval = True
            self.enable_logging = True
            # full profile enables dynamic selection by default
            self.dynamic_model_selection = True
            self.enable_vector_cache = True
            self.enable_vector_persist = True
    # no automatic changes to hybrid weights; user-controlled via env

@lru_cache()
def get_settings() -> AgentSettings:
    s = AgentSettings()  # type: ignore[arg-type]
    s.apply_profile()
    return s

def reset_settings() -> None:
    """Clear cached settings so new env vars / profile apply next call."""
    try:
        get_settings.cache_clear()  # type: ignore[attr-defined]
    except Exception:
        pass

__all__ = ["AgentSettings", "get_settings", "reset_settings"]
