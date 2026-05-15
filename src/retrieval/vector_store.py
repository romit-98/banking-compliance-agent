"""FAISS-backed policy retrieval.

Each Markdown file in data/policies/ is split into one chunk per `## ` heading,
embedded with a small sentence-transformers model, and stored in a FAISS
IndexFlatIP for cosine similarity (vectors are L2-normalised).
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path

import faiss
import numpy as np
from sentence_transformers import SentenceTransformer

from src.config import EMBEDDING_MODEL, FAISS_INDEX_PATH, POLICY_DIR, TOP_K

_STANDARD_FROM_FILENAME = {
    "apra_cps_234.md": "APRA CPS 234",
    "pci_dss_v4.md": "PCI DSS v4.0",
}


@dataclass
class Chunk:
    standard: str
    clause: str
    text: str
    source_file: str


def _split_markdown(md_text: str) -> list[tuple[str, str]]:
    """Split on level-2 headings -> list of (clause_header, body)."""
    parts = re.split(r"\n(?=## )", md_text)
    out: list[tuple[str, str]] = []
    for part in parts:
        part = part.strip()
        if not part.startswith("## "):
            continue
        first_nl = part.find("\n")
        header = part[3:first_nl].strip() if first_nl != -1 else part[3:].strip()
        body = part[first_nl + 1 :].strip() if first_nl != -1 else ""
        clause = header.split("—")[0].strip()
        out.append((clause, f"{header}\n{body}"))
    return out


def load_chunks(policy_dir: Path = POLICY_DIR) -> list[Chunk]:
    chunks: list[Chunk] = []
    for md in sorted(policy_dir.glob("*.md")):
        standard = _STANDARD_FROM_FILENAME.get(md.name, md.stem)
        for clause, body in _split_markdown(md.read_text(encoding="utf-8")):
            chunks.append(Chunk(standard=standard, clause=clause, text=body,
                                source_file=md.name))
    return chunks


def build_index() -> int:
    """Build and persist the FAISS index. Returns number of chunks indexed."""
    chunks = load_chunks()
    if not chunks:
        raise RuntimeError(f"No policy chunks found under {POLICY_DIR}")

    model = SentenceTransformer(EMBEDDING_MODEL)
    embeddings = model.encode([c.text for c in chunks], normalize_embeddings=True,
                              show_progress_bar=False)
    embeddings = np.asarray(embeddings, dtype="float32")

    index = faiss.IndexFlatIP(embeddings.shape[1])
    index.add(embeddings)

    FAISS_INDEX_PATH.mkdir(parents=True, exist_ok=True)
    faiss.write_index(index, str(FAISS_INDEX_PATH / "index.faiss"))
    (FAISS_INDEX_PATH / "chunks.json").write_text(
        json.dumps([c.__dict__ for c in chunks], indent=2), encoding="utf-8"
    )
    return len(chunks)


class PolicyRetriever:
    """Lazy-loaded singleton-ish retriever. Builds the index on first use if missing."""

    _model: SentenceTransformer | None = None
    _index = None
    _chunks: list[Chunk] | None = None

    @classmethod
    def _ensure_loaded(cls) -> None:
        if cls._index is not None:
            return
        idx_path = FAISS_INDEX_PATH / "index.faiss"
        chunks_path = FAISS_INDEX_PATH / "chunks.json"
        if not idx_path.exists() or not chunks_path.exists():
            build_index()
        cls._index = faiss.read_index(str(idx_path))
        cls._chunks = [Chunk(**c) for c in json.loads(chunks_path.read_text(encoding="utf-8"))]
        cls._model = SentenceTransformer(EMBEDDING_MODEL)

    @classmethod
    def query(cls, text: str, k: int = TOP_K) -> list[dict]:
        cls._ensure_loaded()
        assert cls._model is not None and cls._index is not None and cls._chunks is not None
        vec = cls._model.encode([text], normalize_embeddings=True)
        vec = np.asarray(vec, dtype="float32")
        scores, idxs = cls._index.search(vec, k)
        results: list[dict] = []
        for score, idx in zip(scores[0], idxs[0]):
            if idx < 0:
                continue
            c = cls._chunks[idx]
            results.append({
                "standard": c.standard,
                "clause": c.clause,
                "text": c.text,
                "source_file": c.source_file,
                "score": float(score),
            })
        return results


if __name__ == "__main__":
    n = build_index()
    print(f"Indexed {n} policy chunks at {FAISS_INDEX_PATH}")
