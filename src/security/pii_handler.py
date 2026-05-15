"""PII detection and redaction.

Covers AU-specific identifiers (TFN, ABN, Medicare, BSB+account) on top of the
usual email / phone / PAN / IP patterns. PII is replaced with a typed token
before the text is embedded, sent to the LLM, or written to the audit log —
so the raw identifier never leaves the boundary of this module.
"""
from __future__ import annotations

import re
from dataclasses import dataclass


@dataclass
class Redaction:
    pii_type: str
    original: str
    placeholder: str
    start: int
    end: int


# Order matters: longer/specific patterns first so they win the overlap.
_PATTERNS: list[tuple[str, str]] = [
    # 16-digit PAN (with optional spaces / dashes) — Luhn-checked downstream
    ("PAN", r"\b(?:\d[ -]*?){13,19}\b"),
    # AU Tax File Number — 8 or 9 digits, often formatted xxx xxx xxx
    ("AU_TFN", r"\b\d{3}\s?\d{3}\s?\d{2,3}\b"),
    # AU Business Number — 11 digits
    ("AU_ABN", r"\b\d{2}\s?\d{3}\s?\d{3}\s?\d{3}\b"),
    # AU Medicare — 10 digits, often grouped 4-5-1
    ("AU_MEDICARE", r"\b\d{4}\s?\d{5}\s?\d\b"),
    # AU BSB + account — BSB is 6 digits xxx-xxx, account 6–10 digits
    ("AU_BSB_ACCT", r"\b\d{3}-\d{3}\s+\d{6,10}\b"),
    ("EMAIL", r"\b[\w.+-]+@[\w-]+\.[\w.-]+\b"),
    ("PHONE_AU", r"(?:\+?61\s?)?(?:\(0\)|0)?[2-478](?:[ -]?\d){8}"),
    ("IPV4", r"\b(?:\d{1,3}\.){3}\d{1,3}\b"),
]


def _luhn_ok(digits: str) -> bool:
    digits = re.sub(r"\D", "", digits)
    if not 13 <= len(digits) <= 19:
        return False
    total = 0
    for i, ch in enumerate(reversed(digits)):
        n = int(ch)
        if i % 2 == 1:
            n *= 2
            if n > 9:
                n -= 9
        total += n
    return total % 10 == 0


def redact(text: str) -> tuple[str, list[Redaction]]:
    """Replace PII with placeholders of the form [REDACTED_<TYPE>_<n>].

    Returns the redacted text and the list of redactions (in source order).
    """
    redactions: list[Redaction] = []
    spans: list[tuple[int, int, str, str]] = []  # (start, end, type, original)

    for pii_type, pattern in _PATTERNS:
        for m in re.finditer(pattern, text):
            if pii_type == "PAN" and not _luhn_ok(m.group()):
                continue
            # Skip overlaps with already-matched higher-priority spans
            if any(s < m.end() and m.start() < e for s, e, _, _ in spans):
                continue
            spans.append((m.start(), m.end(), pii_type, m.group()))

    spans.sort()
    out_parts: list[str] = []
    cursor = 0
    counters: dict[str, int] = {}
    for start, end, pii_type, original in spans:
        counters[pii_type] = counters.get(pii_type, 0) + 1
        placeholder = f"[REDACTED_{pii_type}_{counters[pii_type]}]"
        out_parts.append(text[cursor:start])
        out_parts.append(placeholder)
        redactions.append(
            Redaction(pii_type=pii_type, original=original, placeholder=placeholder,
                      start=start, end=end)
        )
        cursor = end
    out_parts.append(text[cursor:])
    return "".join(out_parts), redactions


def summarise_redactions(redactions: list[Redaction]) -> list[dict]:
    """Return a JSON-safe summary (no raw PII) suitable for the audit log."""
    return [{"type": r.pii_type, "placeholder": r.placeholder} for r in redactions]
