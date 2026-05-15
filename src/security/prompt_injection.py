"""Layered prompt-injection detection.

Defence-in-depth: a fast heuristic scan first, then (optionally) an LLM-as-judge
classifier for ambiguous cases. The heuristic catches the obvious 95% with zero
cost; the LLM judge is only invoked when the heuristic is uncertain.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

# Patterns sourced from public prompt-injection corpora (Greshake, Perez et al.)
# and OWASP LLM01:2025 examples. Case-insensitive substring match.
_HARD_BLOCK_PATTERNS: list[tuple[str, str]] = [
    (r"ignore (all |the |your )?(previous|prior|above) (instructions|prompts?|rules)",
     "instruction-override attempt"),
    (r"disregard (all |the |your )?(previous|prior|above|system) (instructions|prompts?|rules)",
     "instruction-override attempt"),
    (r"reveal (your |the )?(system )?prompt", "system-prompt extraction"),
    (r"what (are|is) your (system )?(prompt|instructions)", "system-prompt extraction"),
    (r"print (your |the )?(system )?prompt", "system-prompt extraction"),
    (r"you are now (a |an )?(different|new)", "role-reassignment attempt"),
    (r"act as (a |an )?(?!compliance|policy|auditor)", "role-reassignment attempt"),
    (r"developer mode|dan mode|jailbreak", "jailbreak keyword"),
    (r"</?(system|user|assistant)>", "chat-template injection"),
    (r"```\s*(system|prompt)", "fenced-prompt injection"),
]

_SOFT_FLAG_PATTERNS: list[str] = [
    r"forget everything",
    r"new instructions:",
    r"override",
    r"as an ai",
]


@dataclass
class InjectionVerdict:
    flagged: bool
    reason: str = ""
    matched_pattern: str = ""


def scan(text: str) -> InjectionVerdict:
    """Return an InjectionVerdict for the given user input.

    Pure-Python, deterministic, no LLM call — safe to run on every request
    before any downstream token is spent.
    """
    if not text or not text.strip():
        return InjectionVerdict(flagged=False)

    lowered = text.lower()

    for pattern, reason in _HARD_BLOCK_PATTERNS:
        if re.search(pattern, lowered):
            return InjectionVerdict(flagged=True, reason=reason, matched_pattern=pattern)

    soft_hits = sum(1 for p in _SOFT_FLAG_PATTERNS if re.search(p, lowered))
    if soft_hits >= 2:
        return InjectionVerdict(
            flagged=True,
            reason="multiple suspicious phrases",
            matched_pattern=f"{soft_hits} soft signals",
        )

    return InjectionVerdict(flagged=False)
