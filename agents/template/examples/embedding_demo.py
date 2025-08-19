from __future__ import annotations
"""Small demonstration of dense retrieval with optional embeddings & vector cache.

Run:
  python -m agents.template.examples.embedding_demo "your query"
Optionally install extras:
  pip install sentence-transformers faiss-cpu
"""
import sys
from ..config.settings import get_settings
from ..retrieval.retrievers.dense import DenseRetriever
from ..retrieval.pipeline import RetrievalQuery

def main():
    query = sys.argv[1] if len(sys.argv) > 1 else "dynamic model selection in rag"
    settings = get_settings()
    print(f"[SETTINGS] vector_cache={settings.enable_vector_cache}")
    retriever = DenseRetriever(use_vector_cache=settings.enable_vector_cache)
    rq = RetrievalQuery(query_text=query, k_dense=3)
    docs = retriever.retrieve(rq)
    for idx, d in enumerate(docs, 1):
        print(f"{idx}. id={d.id} score={d.metadata.get('score')} cached={d.metadata.get('cached')} text={d.content[:70]}...")

if __name__ == "__main__":
    main()
