"""Supervisor agent — plans the review and routes to specialists.

In this graph the routing is deterministic (retrieval → reasoning → report)
because every compliance question follows the same three-step process. The
supervisor's real job is to extract the *control areas* in scope so the
retrieval agent can craft a better query.
"""
from __future__ import annotations

from langchain_core.messages import HumanMessage, SystemMessage

from src.agents.llm import get_llm
from src.models.state import AgentState

_SYSTEM = """You are the supervisor of a banking compliance review system.
Given a user question about an internal control or scenario, identify the
specific regulatory control areas in scope (e.g. 'cardholder data at rest',
'incident notification timeline', 'audit log integrity').

Respond in the following exact format, one bullet per area, no preamble:

- area: <short label>
  query: <a self-contained retrieval query a librarian could run against APRA CPS 234 and PCI DSS v4.0>
"""


def supervisor_node(state: AgentState) -> AgentState:
    question = state.get("sanitised_question", "")
    llm = get_llm()
    resp = llm.invoke([SystemMessage(content=_SYSTEM), HumanMessage(content=question)])
    plan_text = resp.content if isinstance(resp.content, str) else str(resp.content)

    # Parse the bullet list into retrieval queries; fall back to the raw question.
    queries: list[str] = []
    for line in plan_text.splitlines():
        line = line.strip()
        if line.lower().startswith("query:"):
            queries.append(line.split(":", 1)[1].strip())
    if not queries:
        queries = [question]
    return {"plan": queries}
