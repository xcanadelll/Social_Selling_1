# Relación entre `template` y los agentes de `examples/`

La carpeta `template` define la arquitectura base, utilidades y componentes reutilizables para la construcción de agentes inteligentes en este proyecto. Incluye módulos para gestión de memoria, orquestación, integración con LLMs, observabilidad, herramientas y utilidades comunes.

La subcarpeta `examples/` contiene implementaciones prácticas de agentes que demuestran cómo utilizar y extender la infraestructura proporcionada por `template`. Por ejemplo, el archivo `b2b_social_selling_agent.py` es un agente que puede aprovechar los módulos de `template` para dotarse de capacidades avanzadas (memoria, integración con LLMs, logging, etc.).

**Resumen:**  
- Usa `template` como base para construir agentes robustos y escalables.  
- Los agentes en `examples/` muestran casos de uso y pueden importar/extender cualquier módulo de `template`.  
- Para crear un nuevo agente, se recomienda partir de un ejemplo y aprovechar la arquitectura y utilidades de `template`.

# AI Agent Template (Deterministic-First + Strategic LLM + RAG 2.0 + Human-in-the-Loop)

Este esqueleto propone una arquitectura **"deterministic-first"**: prioriza pasos programáticos (Python) y usa el LLM solo cuando aporta (desambiguación, planning, ranking semántico avanzado, generación controlada). Incluye componentes para:

- Pydantic Schemas fuertes entre etapas
- RAG 2.0 (multi-retrieval + gating + re-ranking + fusion + compression + provenance)
- LangSmith (tracing, evaluación offline y producción)
- LangGraph (orquestación declarativa opcional, branching dinámico, HITL gates)
- Human-in-the-Loop (aprobaciones, clarificaciones, overrides)
- Guardrails y validación estructural
- Observabilidad y métricas custom

## Capas
1. `core/` Dominio, estados, políticas, orquestador (state machine / grafo)
2. `retrieval/` Pipeline RAG 2.0 modular (retrievers, rankers, compressors)
3. `tools/` Acciones deterministas (filesystem, web fetch, cálculos)
4. `llm/` Estrategias de uso del modelo, prompts, guardias
5. `observability/` Tracing + métricas
6. `human/` Integración de pasos HITL (aprobaciones y feedback)
7. `examples/` Ejemplos de uso
8. `tests/` Pruebas mínimas (pipeline, decisiones, retrieval)

## Flujo General (Simplificado)
```
User Query -> GoalSchema -> Policy.decide()
  ├─ Deterministic rule hit? -> Tool / Direct Answer
  ├─ Needs Retrieval? -> RAGPipeline.run()
  │    ├─ Multi-Retrieval (dense + lexical + metadata)
  │    ├─ Gating / Filtering
  │    ├─ Re-ranking (cross-encoder o LLM mini)
  │    ├─ Fusion + Compression + Citations
  │    └─ Context Package
  ├─ Ambiguo? -> LLM Clarify Plan (Prompt) -> maybe HITL Clarification
  ├─ Generate Draft Answer (LLM) con contexto comprimido
  ├─ Guardrails (factualidad, schema, toxicidad opcional)
  ├─ HITL Approval Gate (si configurado)
  └─ Output Final (con provenance)
```

## Human-in-the-Loop (HITL)
Puntos de inserción:
- Clarificación de requerimientos (cuando Policy detecta ambigüedad alta)
- Aprobación de plan antes de ejecución de herramientas peligrosas
- Revisión de respuestas críticas (según tag de sensibilidad)
- Feedback loop (memorización selectiva)

## Extender
- Añade nuevos retrievers en `retrieval/retrievers/`
- Añade herramientas en `tools/concrete/` y regístralas en `tools/registry.py`
- Ajusta prompts en `llm/prompts/`
- Inserta nodos LangGraph avanzados cuando el branching crezca

## Dependencias Opcionales
Algunas librerías se cargan de forma *lazy* para reducir cold-start (ej. `sentence_transformers`, `rank_bm25`). Ajusta `requirements.txt` si deseas entorno mínimo.

Embedding denso:
```
pip install sentence-transformers
```
Si no está instalado, el DenseRetriever devuelve resultados mock y la pipeline sigue funcionando.

Demo rápida embeddings:
```
python -m agents.template.examples.embedding_demo "retrieval augmented generation"
```
Con FAISS opcional (si instalado) marcará metadata `cached=True`.

### Persistencia Vector Store (Opcional)
Activar:
```
set AGENT_ENABLE_VECTOR_PERSIST=true
set AGENT_VECTOR_STORE_PATH=./data/vector_store
```
El retriever denso guardará `meta.json`, `vectors.json` y opcionalmente `index.faiss`. Si no existen permisos o falla, degrada silenciosamente.
Consultar store persistido:
```
python -m agents.template.examples.vector_store_query "rag pipeline" 5
```

## Seguridad / Guardrails
- Validación Pydantic previa y posterior a LLM
- Limites de tokens y truncado seguro
- Verificación de citas / fuentes antes del release final

### Guardias Implementadas
### Logging Estructurado
Si `enable_logging=true` el orquestador intentará configurar `structlog` (si está instalado). Para salida JSON:
```
set AGENT_ENABLE_LOGGING=true
set AGENT_LOG_JSON=true
```
Fallback a `print` si `structlog` no existe.

### Exportador Prometheus (Opcional)
Activar servidor embebido (requiere `prometheus_client`):
python -m agents.template.examples.metrics_server
```
Endpoint: `http://localhost:8010/metrics`

Campos exportados: subset de métricas principales (`iterations`, tokens, costes, dense_* y guardrails). Se pueden ampliar editando `observability/prometheus.py`.
Suite ejecutada post-generación (si `enable_guardrails=true`):

| Guardia | Propósito | Señales |
|---------|-----------|---------|
| `empty` | Evitar respuestas vacías | salida vacía tras strip |
| `basic` | Marcadores o placeholders sin resolver | `<<` y `>>` |
| `length` | Protección contra desbordes / flooding | longitud > 5000 chars |
| `pii_simple` | Detección heurística de PII ligera | email, teléfono, patrón tarjeta |
| `leakage` | Señales de secretos internos | marcadores: API_KEY, SECRET, etc. |

Cada guard devuelve `{flagged, reasons, guard}`. El agregado se refleja en:
- `state.guardrails_report` (lista de dicts)
- `state.guardrails_flagged` (bool)
Si alguna se activa, se añade anotación `[GUARDRAILS_FLAGGED]` al output.

Extensión futura: acción bloqueante, severidad configurable, métricas de ratio de flagging.

## Próximos pasos sugeridos
1. Instalar dependencias
2. Ejecutar tests básicos
3. Activar LangSmith (exportando `LANGCHAIN_API_KEY` si procede)
4. Iterar prompts de ranking / compression

## Feature Flags & Perfiles
Controla capacidades sin tocar código ajustando variables de entorno:

Perfiles (`AGENT_PROFILE`):
- `minimal`: desactiva RAG, compresión, rerank, guardrails, memoria, HITL (solo core + LLM mock)
- `rag`: activa RAG + compresión + rerank placeholders + memoria básica
- `full_enterprise`: todo activado (HITL, guardrails, eval)

Flags individuales (prefijo `AGENT_`):
```
enable_rag, enable_rerank, enable_compression, enable_llm,
enable_hitl, enable_memory, enable_guardrails, enable_graph,
enable_tracing, enable_eval, enable_logging, log_json,
dynamic_model_selection, llm_cost_budget_usd
```
Ejemplo override puntual:
```
AGENT_PROFILE=rag AGENT_ENABLE_GUARDRAILS=false python -m agents.template.examples.simple_agent
```

## Métricas & Observabilidad
El orquestador mantiene un diccionario `metrics` con:
- `iterations`
- `retrieval_calls`, `llm_calls`, `clarify_calls`
- `retrieved_tokens`, `generated_tokens` (simulados si no hay API key)
- `phase_times_ms` (por fase)
- `total_time_ms` (derivado en export)
- `guardrails_flagged_count` (número de pasos LLM con alguna guardia activada)

### Métricas de Recuperación Densa (DenseRetriever)
Se añaden métricas específicas para el paso de recuperación densa:

- `dense_latency_ms`: Tiempo de ejecución del retriever denso (milisegundos)
- `dense_docs`: Número de documentos devueltos por el retriever denso
- `dense_avg_score`: Score medio de similitud/coseno de los documentos recuperados
- `vector_cached`: 1 si se usó vector store/ANN (FAISS), 0 si cálculo directo

Estas métricas se exportan junto con el resto del snapshot:
```python
from agents.template.observability.metrics import export_metrics
snap = export_metrics(orchestrator)
print(snap['dense_latency_ms'], snap['dense_docs'], snap['dense_avg_score'], snap['vector_cached'])
```
Permiten auditar el rendimiento y la calidad de la recuperación semántica, así como monitorizar el uso de aceleración ANN.

Export JSON estable:
```python
from agents.template.observability.metrics import export_metrics
snap = export_metrics(orchestrator)
print(snap)
```
Los timestamps internos (`start_time`, `end_time`) se eliminan del snapshot para estabilidad.

### Trazas
`safe_trace` y `span()` no fallan si LangSmith / structlog no están instalados.

### Próximas mejoras (planned)
- Export Prometheus
- Logging estructurado configurable (niveles / formato)
- Selección dinámica de modelo basada en coste / latencia / calidad

## Costes & Pricing
El orquestador estima coste en USD por ejecución usando un mapa de pricing por modelo
(`llm/pricing.py`). Cada entrada define `prompt` y `completion` como precio por 1K tokens.

Ejemplo (`MODEL_PRICING`):
```python
MODEL_PRICING = {
  "gpt-4o-mini": {"prompt": 0.50, "completion": 1.50},
  "gpt-4o": {"prompt": 5.00, "completion": 15.00},
  "mock-small": {"prompt": 0.10, "completion": 0.10},
}
```

Campos de métricas añadidos:
```
prompt_tokens  -> tokens_prompt (estado)
generated_tokens -> tokens_generated (completion)
retrieved_tokens -> tokens_retrieved (contexto RAG sintetizado)
cost_prompt_usd
cost_completion_usd
cost_total_usd
```

Fórmula:
```
cost_prompt_usd = (prompt_tokens / 1000) * pricing[prompt]
cost_completion_usd = (generated_tokens / 1000) * pricing[completion]
cost_total_usd = cost_prompt_usd + cost_completion_usd
```

Si el modelo (`AGENT_LLM_MODEL`) no figura en el mapa se usa `DEFAULT_PRICING`.

Uso rápido para obtener snapshot estable:
```python
from agents.template.observability.metrics import export_metrics
snap = export_metrics(orchestrator)
print(snap['cost_total_usd'])
```

Próximas extensiones:
- Auto-routing coste/calidad (p.ej. long-context -> mini, reasoning -> full)
- Registro histórico de coste por request id
- Alertas (budget thresholds) vía callbacks u observability backend

Nota: Los valores actuales son placeholders. Sustituir por tarifas vigentes del proveedor.

## Selección Dinámica de Modelo
Cuando `AGENT_DYNAMIC_MODEL_SELECTION=true` el agente elige el modelo LLM por llamada usando una heurística ligera:

Heurística (en `llm/selection.py`):
- Long prompts (tokens estimados > 1800) -> modelo primario económico (`gpt-4o-mini`).
- Alta ambigüedad (>0.4) o modos de refinamiento -> intenta modelo premium (`gpt-4o`) si coste proyectado < 80% del presupuesto.
- Si coste proyectado del modelo elegido supera 120% del presupuesto (`llm_cost_budget_usd`) -> fallback a uno más barato.
- Presupuesto suave (soft budget): no corta ejecución, solo guía selección.

Campos añadidos:
- `chosen_model` (en snapshot de métricas / estado)
- `model_selection_rationale` (motivos concatenados de la heurística)

Activación:
```bash
set AGENT_DYNAMIC_MODEL_SELECTION=true  # Windows PowerShell
set AGENT_LLM_COST_BUDGET_USD=0.40
python -m agents.template.examples.simple_agent
```

Desactivar dinámico y fijar manual:
```bash
set AGENT_DYNAMIC_MODEL_SELECTION=false
set AGENT_LLM_MODEL=gpt-4o-mini
```

Próximas mejoras previstas:
- Registro del "rationale" de selección en métricas
- Estadísticas de latencia/éxito por modelo para adaptar heurística
- Bandits / multi-armed experimentation

## Aviso Codacy / Seguridad
Este esqueleto crea archivos; ejecuta tu pipeline de análisis (Codacy / SAST) tras instalar dependencias. Agrega secretos vía variables de entorno, nunca en código.

---
