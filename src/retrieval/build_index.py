"""CLI entry point: python -m src.retrieval.build_index"""
from src.retrieval.vector_store import build_index

if __name__ == "__main__":
    n = build_index()
    print(f"Indexed {n} policy chunks.")
