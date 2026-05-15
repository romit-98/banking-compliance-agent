"""Shared state schema for the LangGraph workflow + the final report schema."""
from __future__ import annotations

from typing import Literal, TypedDict

from pydantic import BaseModel, Field


Severity = Literal["compliant", "low", "medium", "high", "critical"]


class PolicyCitation(BaseModel):
    standard: str = Field(description="e.g. 'APRA CPS 234' or 'PCI DSS v4.0'")
    clause: str = Field(description="Clause / requirement ID, e.g. 'Para 23' or 'Req 3.5.1'")
    excerpt: str = Field(description="Short verbatim excerpt of the cited clause")
    source_file: str = Field(description="Filename within data/policies/")


class Finding(BaseModel):
    title: str
    severity: Severity
    obligation: str = Field(description="What the regulator requires")
    observation: str = Field(description="What the user's scenario does today")
    gap: str = Field(description="Delta between obligation and observation; empty if compliant")
    recommendation: str
    citations: list[PolicyCitation]


class ComplianceReport(BaseModel):
    """Deterministic structured output returned by the report-generator agent."""

    question: str
    overall_severity: Severity
    summary: str
    findings: list[Finding]
    confidence: float = Field(ge=0.0, le=1.0)


class AgentState(TypedDict, total=False):
    """Graph state — every node reads/writes a subset of these keys."""

    # Input
    raw_question: str
    user_id: str
    trace_id: str

    # After guardrails
    sanitised_question: str
    pii_redactions: list[dict]
    injection_flagged: bool
    injection_reason: str

    # After supervisor planning
    plan: list[str]

    # After retrieval
    retrieved_clauses: list[dict]

    # After policy reasoning
    reasoning_notes: str

    # Final
    report: dict
    blocked: bool
    error: str
