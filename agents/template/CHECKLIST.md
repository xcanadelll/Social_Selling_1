# Plantilla de Agente – Checklist de Progreso

Leyenda: ✅ Hecho | 🔄 En curso | ⏳ Pendiente | 🚧 Parcial | 💤 Diferido

## 1. Fundamentos
- ✅ Core: Modelos de dominio (AgentState, Decision, etc.)
- ✅ Política de decisión determinista-first
- ✅ Orquestador (loop + handlers básicos)
- ✅ Ejemplo `simple_agent` funcionando
- ✅ Separación requirements base vs extras
- ✅ Decorador de trazas seguro (safe_trace)
- ✅ Fix loop infinito de CLARIFY

## 2. Retrieval / RAG 2.0
- ✅ Pipeline scaffolding (RetrievalPipeline)
- ✅ Retriever lexical placeholder
- ✅ Retriever dense placeholder
- ✅ Ranker placeholder
- ✅ Compresor básico + contexto comprimido
- 🚧 Citations / Provenance (estructura mínima en docs, falta robustecer)
- ⏳ Fusion multi-canal real (weights, BM25 + vector real)
- ⏳ Embeddings reales (carga modelos / API)
- ⏳ Re-ranker real (cross-encoder / API)
- ⏳ Estrategias avanzadas de compresión (map-reduce, selective)
- 💤 Diversidad / MMR

## 3. Estrategia LLM
- ✅ Abstracción LLMStrategy + mock fallback
- ✅ Prompts base (plan, rerank, compress, answer)
- ⏳ Structured output estricta (validación pydantic en respuesta)
- ⏳ Tool / function calling integrado
- ⏳ Selección dinámica de modelo según coste / task

## 4. Memoria
- ✅ Store in-memory + salience básica
- ✅ Resumen placeholder
- ⏳ Persistencia (FS / vector DB)
- ⏳ Compacción incremental / episodic summary
- ⏳ Políticas de promoción (short → long term)

## 5. Human-In-The-Loop (HITL)
- ✅ Tipos de decisión CLARIFY / HUMAN_GATE
- ✅ Modelos ReviewRequest/Response
- ✅ Simulación de aclaración (reduce ambiguity)
- ⏳ Cola externa / callback integration
- ⏳ Interfaz CLI interactiva
- 💤 UI web ligera

## 6. Guardrails & Safety
- ✅ Guard heurístico simple
- ⏳ PII / Toxicidad / Factuality detectores
- ⏳ Redaction pipeline
- 💤 Política configurable multi-nivel (strict / relaxed)

## 7. Observabilidad & Métricas
- ✅ Span context manager
- ✅ Safe trace (fallback si LangSmith no está)
 - ✅ Contadores métricas (llm_calls, retrieved_tokens, generated_tokens, latency)
 - 🚧 Export métricas (JSON snapshot util) (parcial – falta Prometheus)
 - 🚧 Logging estructurado (structlog + flags enable_logging / log_json)

## 8. Config & Feature Flags (PRIORIDAD ACTUAL)
- ✅ Pydantic Settings central
- ✅ Feature flags: enable_rag, enable_rerank, enable_compression, enable_llm, enable_hitl, enable_memory, enable_guardrails, enable_graph, enable_tracing, enable_eval
- ✅ Perfiles (minimal, rag, full_enterprise)
- ✅ Fábricas perezosas (retrieval, llm, guardrails) según flags
- ✅ Orquestador consulta flags antes de cada handler (gating + métricas)
 - ✅ Métricas de tokens (retrieved vs generated) y simulación cuando LLM deshabilitado

## 9. CLI & Developer UX
- ⏳ Entry point `python -m agents.template.cli`/`agent` script
- ⏳ Flags para override de perfil y toggles
- ⏳ Modo interactivo paso a paso

## 10. Evaluación & Testing
✅ Test unitario política inicial
✅ Test básico agente mínimo
Nota: Para ejecutar los tests correctamente, usa `set PYTHONPATH=c:/ai-cookbook - copia` antes de `pytest`.

## 11. Performance & Scaling
- ⏳ Batch retrieval / prefetch
- ⏳ Async / concurrency orchestration
- ⏳ Caching (prompt + retrieval)
- 💤 Streaming incremental de respuesta

## 12. LangGraph Integración
- ⏳ Graph opcional espejo del orquestador actual
- 💤 Subgraph para RAG branches

## 13. Plugins / Herramientas
- ✅ Registry básico de tools
- ⏳ Carga dinámica (entry points / config)
- ⏳ Sandbox / timeouts por tool

## 14. Seguridad & Compliance
- ⏳ Redacción logs sensibles
- ⏳ Trazabilidad de inputs/outputs (hash chain)
- 💤 Data retention policy

## 15. Documentación
- ✅ README arquitectura inicial
- ⏳ Actualizar README con flags y perfiles
- ⏳ Guía de despliegue mínimo
- ⏳ Ejemplos avanzados (perfil enterprise, evaluación)

## 16. Roadmap Inmediato (Siguiente Bloque de Trabajo)
1. (Obs) Export JSON métricas + helper (en progreso)
2. (Docs) Actualizar README con flags, perfiles y campos de métricas
3. (Tests) Añadir test export_metrics
4. (Obs) Logging estructurado (niveles + formato)
5. (RAG) Embeddings reales (selección de proveedor)

## 17. Resumen de Progreso
- Fundamentos: 100%
- Retrieval base: ~55% (placeholders listos, falta implementación real)
- LLM base: ~40%
- Memoria: ~30%
- HITL: ~35%
- Guardrails: ~15%
- Observabilidad: ~30%
- Config & Flags: 100%
- Resto (CLI, evaluación, performance, etc.): <10%

## 18. Notas
- Priorizar Config & Flags antes de añadir complejidad RAG real
- Mantener dependencias pesadas en extras hasta validar interfaz
- Añadir métricas justo tras flags para medir decisiones

---
Para actualizar: marca el emoji apropiado y añade fecha si relevante.
