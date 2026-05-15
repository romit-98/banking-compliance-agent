"""Append-only, hash-chained audit log.

Each line is a JSON object whose `prev_hash` field equals the SHA-256 of the
*previous* line. Any tampering — insertion, deletion, edit — breaks the chain
and is detectable by replaying the log. This satisfies the "evidence of control
operation" expectation in APRA CPS 234 Para 33 and the audit-trail integrity
requirement in PCI DSS v4.0 Req 10.3.4.
"""
from __future__ import annotations

import hashlib
import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from src.config import AUDIT_LOG_PATH

_GENESIS = "0" * 64


def _sha256(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def _last_hash(path: Path) -> str:
    if not path.exists() or path.stat().st_size == 0:
        return _GENESIS
    with path.open("rb") as f:
        # Read backwards to find the last non-empty line cheaply.
        f.seek(0, os.SEEK_END)
        size = f.tell()
        block = 1024
        data = b""
        while size > 0 and b"\n" not in data[:-1]:
            step = min(block, size)
            size -= step
            f.seek(size)
            data = f.read(step) + data
        last_line = data.strip().splitlines()[-1].decode("utf-8")
    return _sha256(last_line)


def log_event(event: dict[str, Any]) -> None:
    """Append a single event. `event` must be JSON-serialisable and must NOT
    contain raw PII — callers should pass through `pii_handler.redact` first.
    """
    path = Path(AUDIT_LOG_PATH)
    path.parent.mkdir(parents=True, exist_ok=True)

    record = {
        "ts": datetime.now(timezone.utc).isoformat(),
        "prev_hash": _last_hash(path),
        **event,
    }
    line = json.dumps(record, sort_keys=True, separators=(",", ":"))
    with path.open("a", encoding="utf-8") as f:
        f.write(line + "\n")


def verify_chain(path: Path | None = None) -> tuple[bool, int]:
    """Replay the log and confirm every prev_hash matches.

    Returns (ok, line_number_of_first_break). line_number is 1-indexed; 0 means
    no break.
    """
    path = path or Path(AUDIT_LOG_PATH)
    if not path.exists():
        return True, 0
    expected = _GENESIS
    with path.open("r", encoding="utf-8") as f:
        for i, raw in enumerate(f, start=1):
            raw = raw.strip()
            if not raw:
                continue
            rec = json.loads(raw)
            if rec.get("prev_hash") != expected:
                return False, i
            expected = _sha256(raw)
    return True, 0
