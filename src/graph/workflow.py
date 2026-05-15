"""LangGraph wiring.

       guardrails ──► supervisor ──► retrieval ──► policy ──► report ──► END
              │
              └──(blocked)──► END
"""
from __future__ import annotations

import uuid

from langgraph.graph import END, StateGraph

from src.agents.policy_agent import policy_node
from src.agents.report_agent import report_node
from src.agents.retrieval_agent import retrieval_node
from src.agents.supervisor import supervisor_node
from src.models.state import AgentState
from src.security.audit_logger import log_event
from src.security.pii_handler import redact, summarise_redactions
from src.security.prompt_injection import scan


def guardrails_node(state: AgentState) -> AgentState:
    raw = state.get("raw_question", "")
    trace_id = state.get("trace_id") or str(uuid.uuid4())
    user_id = state.get("user_id", "anonymous")

    verdict = scan(raw)
    if verdict.flagged:
        log_event({
            "trace_id": trace_id,
            "user_id": user_id,
            "event": "injection_blocked",
            "reason": verdict.reason,
            "pattern": verdict.matched_pattern,
        })
        return {
            "trace_id": trace_id,
            "blocked": True,
            "injection_flagged": True,
            "injection_reason": verdict.reason,
            "sanitised_question": "",
        }

    sanitised, redactions = redact(raw)
    log_event({
        "trace_id": trace_id,
        "user_id": user_id,
        "event": "request_accepted",
        "redactions": summarise_redactions(redactions),
        "question_hash": _hash(raw),
    })
    return {
        "trace_id": trace_id,
        "blocked": False,
        "injection_flagged": False,
        "sanitised_question": sanitised,
        "pii_redactions": summarise_redactions(redactions),
    }


def _hash(s: str) -> str:
    import hashlib
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def _route_after_guardrails(state: AgentState) -> str:
    return "blocked" if state.get("blocked") else "ok"


def audit_finalise_node(state: AgentState) -> AgentState:
    log_event({
        "trace_id": state.get("trace_id", ""),
        "user_id": state.get("user_id", "anonymous"),
        "event": "report_emitted",
        "overall_severity": (state.get("report") or {}).get("overall_severity", "unknown"),
        "n_findings": len((state.get("report") or {}).get("findings", [])),
    })
    return {}


def build_graph():
    g: StateGraph = StateGraph(AgentState)
    g.add_node("guardrails", guardrails_node)
    g.add_node("supervisor", supervisor_node)
    g.add_node("retrieval", retrieval_node)
    g.add_node("policy", policy_node)
    g.add_node("report", report_node)
    g.add_node("audit", audit_finalise_node)

    g.set_entry_point("guardrails")
    g.add_conditional_edges("guardrails", _route_after_guardrails,
                            {"ok": "supervisor", "blocked": END})
    g.add_edge("supervisor", "retrieval")
    g.add_edge("retrieval", "policy")
    g.add_edge("policy", "report")
    g.add_edge("report", "audit")
    g.add_edge("audit", END)
    return g.compile()


_GRAPH = None


def run(question: str, user_id: str = "demo") -> AgentState:
    global _GRAPH
    if _GRAPH is None:
        _GRAPH = build_graph()
    initial: AgentState = {"raw_question": question, "user_id": user_id}
    return _GRAPH.invoke(initial)
