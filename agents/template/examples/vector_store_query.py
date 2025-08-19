from __future__ import annotations
"""Query a persisted vector store.

Usage:
  python -m agents.template.examples.vector_store_query "your query" 5
Environment / settings:
  AGENT_VECTOR_STORE_PATH (default: data/vector_store)

If no persisted store exists, instructs how to create one (run any retrieval with persistence enabled).
"""
import sys
import os
from ..config.settings import get_settings
from ..retrieval.vector_store import VectorStore
from ..retrieval.retrievers.dense import DenseRetriever
from ..retrieval.pipeline import RetrievalQuery


def main():
    query = sys.argv[1] if len(sys.argv) > 1 else "rag pipeline components"
    k = int(sys.argv[2]) if len(sys.argv) > 2 else 5
    settings = get_settings()
    base_path = getattr(settings, 'vector_store_path', 'data/vector_store')
    dense_path = os.path.join(base_path, 'dense')
    try:
        store = VectorStore.load(dense_path)
        print(f"[LOADED] Vector store from {dense_path}")
        # Need a vector for query -> reuse DenseRetriever encode (will not rebuild corpus store)
        retriever = DenseRetriever(use_vector_cache=False)  # we only need its model to encode query
        if retriever._model is None:
            print("[WARN] sentence_transformers not installed; cannot encode query. Install it first.")
            return
        q_emb = retriever._model.encode([query])[0]  # type: ignore
        hits = store.query(q_emb, k=k)
        print(f"Top {len(hits)} results:")
        # Map id to text using retriever's internal docs as fallback; in real usage you would load doc store
        doc_map = {doc_id: text for doc_id, text in retriever._docs}
        for rank, (doc_id, score) in enumerate(hits, 1):
            snippet = (doc_map.get(doc_id, '')[:80] + '...') if doc_id in doc_map else '[no text available]'
            print(f"{rank}. {doc_id} score={score:.4f} text={snippet}")
    except FileNotFoundError:
        print(f"[MISSING] No persisted store at {dense_path}.")
        print("Create one by running a retrieval with persistence enabled, e.g.:")
        print("  set AGENT_ENABLE_VECTOR_PERSIST=true")
        print("  python -m agents.template.examples.simple_agent")

if __name__ == "__main__":
    main()
