"""Report-generator agent — emits a structured ComplianceReport (Pydantic).

We use Groq's JSON-mode-style response_format via `with_structured_output` on
the LangChain wrapper, which validates against our Pydantic schema before the
result reaches the user.
"""
from __future__ import annotations

import json

from langchain_core.messages import HumanMessage, SystemMessage

from src.agents.llm import get_llm
from src.models.state import AgentState, ComplianceReport

_SYSTEM = """You are a compliance report generator. Given a scenario, the
retrieved policy clauses, and an analyst's reasoning notes, emit a single JSON
object that strictly matches the ComplianceReport schema.

Rules:
- `findings[].citations` MUST be drawn only from the retrieved clauses.
- `overall_severity` must equal the highest severity across findings (ordering:
  compliant < low < medium < high < critical).
- `confidence` is your own calibration in [0,1]; lower it if retrieved clauses
  were weak or the scenario was ambiguous.
- Be terse: no marketing language, no hedging beyond what the reasoning notes say.
"""


def _format_clauses(clauses: list[dict]) -> str:
    return "\n\n".join(
        f"[{c['standard']} — {c['clause']}] (file={c['source_file']})\n{c['text']}"
        for c in clauses
    )


def report_node(state: AgentState) -> AgentState:
    question = state.get("sanitised_question", "")
    clauses = state.get("retrieved_clauses") or []
    notes = state.get("reasoning_notes", "")

    user_msg = (
        f"SCENARIO:\n{question}\n\n"
        f"RETRIEVED CLAUSES:\n{_format_clauses(clauses)}\n\n"
        f"REASONING NOTES:\n{notes}"
    )

    llm = get_llm()
    structured = llm.with_structured_output(ComplianceReport)
    try:
        report: ComplianceReport = structured.invoke(
            [SystemMessage(content=_SYSTEM), HumanMessage(content=user_msg)]
        )
        return {"report": json.loads(report.model_dump_json())}
    except Exception as e:  # noqa: BLE001 — surface schema/LLM failures to the UI
        return {"report": {}, "error": f"report generation failed: {e}"}
