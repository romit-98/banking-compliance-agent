# Architecture

## Graph topology

The system is a single LangGraph `StateGraph` over a typed `AgentState`
TypedDict. Six nodes, one conditional edge, no cycles:

| Node | Type | Inputs read from state | Outputs written to state |
|---|---|---|---|
| `guardrails` | pure-python | `raw_question`, `user_id` | `sanitised_question`, `pii_redactions`, `injection_flagged`, `blocked`, `trace_id` |
| `supervisor` | LLM (Groq) | `sanitised_question` | `plan: list[str]` |
| `retrieval` | FAISS query | `plan` | `retrieved_clauses: list[dict]` |
| `policy` | LLM (Groq) | `sanitised_question`, `retrieved_clauses` | `reasoning_notes: str` |
| `report` | LLM + Pydantic | all of the above | `report: dict` |
| `audit` | pure-python | `report`, `trace_id` | (writes audit log) |

The only branching point is after `guardrails`: if the input was flagged the
graph short-circuits to `END` and no LLM tokens are spent.

## Why LangGraph and not a single chained prompt?

Three reasons:

1. **Separation of concerns.** Routing, retrieval, reasoning, and report
   formatting each have distinct failure modes. A bad retrieval shouldn't
   contaminate report formatting; isolating them in nodes lets us test and
   evolve each independently.
2. **Deterministic short-circuits.** Guardrails are pure-python and run before
   any LLM tokens are spent. Single-prompt designs leak budget on blocked
   requests.
3. **Structured output at the boundary.** Only the report node uses
   `with_structured_output(ComplianceReport)`. The earlier nodes are free to
   emit unconstrained text where flexibility helps, while the final user-facing
   artefact is schema-validated.

## State propagation

Each node returns a *partial* state dict. LangGraph merges it into the running
state, so nodes never need to re-emit fields they didn't change.

## Determinism knobs

- `LLM_TEMPERATURE = 0.1` in `src/config.py` — low enough for reproducible
  routing/reasoning, high enough to avoid pathological repetition.
- `IndexFlatIP` over normalised embeddings gives stable, exact top-_k_ — no
  HNSW randomness.
- Pydantic schema validation on the report makes downstream consumers
  (the UI, the JSON export) immune to LLM drift in field shape.

## Extension points

- Add a new policy standard: drop a Markdown file in `data/policies/` with
  `## ` headings per clause, re-run `python -m src.retrieval.build_index`.
- Add a new specialist agent (e.g. a "control-tester" that drafts test
  procedures): write a node in `src/agents/`, wire it into `workflow.py`.
- Swap the LLM provider: edit `src/agents/llm.py`. Everything else is
  provider-agnostic.
