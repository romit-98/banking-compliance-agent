"""Policy reasoning agent — maps retrieved clauses to the user's scenario."""
from __future__ import annotations

from langchain_core.messages import HumanMessage, SystemMessage

from src.agents.llm import get_llm
from src.models.state import AgentState

_SYSTEM = """You are a senior compliance analyst at an Australian ADI.

You will be given:
1. A scenario or control question from a first-line reviewer.
2. A set of policy clauses retrieved from APRA CPS 234 and PCI DSS v4.0.

Produce a concise reasoning note (<= 250 words) that, for each clause in scope,
states (a) what the regulator requires, (b) what the scenario does today,
(c) whether there is a gap, and (d) why. Do not invent clauses that were not
retrieved. If the retrieved clauses are insufficient to reach a conclusion,
say so explicitly.

Be direct and evidence-led. No bullet padding."""


def _format_clauses(clauses: list[dict]) -> str:
    out = []
    for c in clauses:
        out.append(
            f"[{c['standard']} — {c['clause']}] (score={c['score']:.2f})\n{c['text']}"
        )
    return "\n\n".join(out)


def policy_node(state: AgentState) -> AgentState:
    question = state.get("sanitised_question", "")
    clauses = state.get("retrieved_clauses") or []
    if not clauses:
        return {"reasoning_notes": "No relevant policy clauses retrieved — unable to reason."}

    user_msg = f"SCENARIO:\n{question}\n\nRETRIEVED CLAUSES:\n{_format_clauses(clauses)}"
    llm = get_llm()
    resp = llm.invoke([SystemMessage(content=_SYSTEM), HumanMessage(content=user_msg)])
    text = resp.content if isinstance(resp.content, str) else str(resp.content)
    return {"reasoning_notes": text}
