"""Centralised configuration loaded from environment / .env."""
from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

ROOT = Path(__file__).resolve().parent.parent

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2")

FAISS_INDEX_PATH = ROOT / os.getenv("FAISS_INDEX_PATH", "data/faiss_index")
POLICY_DIR = ROOT / "data" / "policies"
AUDIT_LOG_PATH = ROOT / os.getenv("AUDIT_LOG_PATH", "audit/audit.log.jsonl")

TOP_K = int(os.getenv("TOP_K", "4"))

# LLM determinism knobs — kept low for compliance reproducibility
LLM_TEMPERATURE = 0.1
LLM_MAX_TOKENS = 1500
