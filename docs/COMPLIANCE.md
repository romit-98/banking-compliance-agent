# Compliance mapping

How each engineering control in this repo maps to an obligation in
APRA CPS 234 or PCI DSS v4.0.

| Control in this repo | File | Maps to |
|---|---|---|
| Input prompt-injection scan before any LLM call | [`src/security/prompt_injection.py`](../src/security/prompt_injection.py) | CPS 234 Para 23 ("controls implemented … commensurate with vulnerabilities and threats"); OWASP LLM01:2025 |
| PII redaction before embedding, logging, or LLM dispatch | [`src/security/pii_handler.py`](../src/security/pii_handler.py) | PCI DSS Req 3.5.1 (PAN rendered unreadable at rest, including in operational telemetry); Privacy Act 1988 APP 11 |
| Hash-chained append-only audit log | [`src/security/audit_logger.py`](../src/security/audit_logger.py) | PCI DSS Req 10.2.1 + 10.3.4 (audit logs capture user actions + integrity-protected); CPS 234 Para 33 (evidence of detection and response) |
| Trace ID per request | [`src/graph/workflow.py`](../src/graph/workflow.py) | CPS 234 Para 27 (testability of control effectiveness — every request is replayable) |
| Structured, schema-validated report | [`src/models/state.py`](../src/models/state.py) (`ComplianceReport`) | CPS 234 Para 19 (policy framework provides "direction on responsibilities") — consistent output structure means downstream consumers can rely on the shape |
| Deterministic policy retrieval (`IndexFlatIP`, low temperature) | [`src/retrieval/vector_store.py`](../src/retrieval/vector_store.py), [`src/config.py`](../src/config.py) | CPS 234 Para 27 (reproducible testing of control effectiveness) |
| Citation back to a specific clause + source file in every finding | [`src/agents/report_agent.py`](../src/agents/report_agent.py) | CPS 234 Para 13 (Board accountability requires traceable evidence); audit defensibility |
| Genesis hash (`"0"×64`) anchors the audit chain | [`src/security/audit_logger.py`](../src/security/audit_logger.py) | PCI DSS Req 10.3.4 (chain integrity verifiable from a known starting point) |

## What this project does *not* claim to do

- It is **not** a control self-assessment for an entity — it is an analyst
  productivity tool. Findings must be reviewed and signed off by a human.
- It does **not** ship the licensed text of either standard. The bundled
  policy corpus is a public-summary paraphrase suitable only for demo.
- It does **not** transmit data outside the local machine *except* the
  sanitised prompt sent to Groq's API. If your environment requires
  data-sovereignty controls, swap `src/agents/llm.py` for a self-hosted
  model.
