"""Retrieval agent — runs each planned query through the FAISS store and
de-duplicates clauses across queries.
"""
from __future__ import annotations

from src.models.state import AgentState
from src.retrieval.vector_store import PolicyRetriever


def retrieval_node(state: AgentState) -> AgentState:
    queries = state.get("plan") or [state.get("sanitised_question", "")]
    seen: set[tuple[str, str]] = set()
    merged: list[dict] = []
    for q in queries:
        for hit in PolicyRetriever.query(q):
            key = (hit["standard"], hit["clause"])
            if key in seen:
                continue
            seen.add(key)
            merged.append(hit)
    # Sort by score descending so the most relevant clauses come first.
    merged.sort(key=lambda h: h["score"], reverse=True)
    return {"retrieved_clauses": merged[:8]}
