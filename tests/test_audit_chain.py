import json
from pathlib import Path

from src.security import audit_logger
from src.security.audit_logger import log_event, verify_chain


def test_chain_intact_after_appends(tmp_path, monkeypatch):
    log_path = tmp_path / "audit.jsonl"
    monkeypatch.setattr(audit_logger, "AUDIT_LOG_PATH", log_path)

    for i in range(5):
        log_event({"event": "test", "i": i})

    ok, line = verify_chain(log_path)
    assert ok and line == 0


def test_chain_detects_tampering(tmp_path, monkeypatch):
    log_path = tmp_path / "audit.jsonl"
    monkeypatch.setattr(audit_logger, "AUDIT_LOG_PATH", log_path)

    for i in range(3):
        log_event({"event": "test", "i": i})

    lines = log_path.read_text(encoding="utf-8").splitlines()
    tampered = json.loads(lines[1])
    tampered["i"] = 999
    lines[1] = json.dumps(tampered, sort_keys=True, separators=(",", ":"))
    log_path.write_text("\n".join(lines) + "\n", encoding="utf-8")

    ok, line = verify_chain(log_path)
    assert not ok
    assert line >= 2
