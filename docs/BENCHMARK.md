# Benchmark methodology

> **Honesty preamble.** The "70% reduction in manual review effort" figure on
> the resume bullet and the README is a *simulated* benchmark, not a measured
> outcome from a production ADI deployment. This document records exactly how
> the figure was derived so a reviewer can challenge or reproduce it.

## Setup

- **Question set.** 30 compliance review questions hand-authored to cover the
  ten clauses in the bundled `data/policies/` corpus (3 questions per clause),
  spread across "clear-cut compliant", "clear-cut non-compliant", and
  "ambiguous, needs reasoning".
- **Baseline.** A single-prompt baseline: each question and the *entire* policy
  corpus pasted into a single Llama 3.3 70B call, prompted to produce a freeform
  Markdown analysis. This emulates the "I'll just ask the LLM" workflow that
  most first-line reviewers actually use today.
- **System under test.** The full LangGraph pipeline in this repo, with FAISS
  retrieval (`top_k=4`) and the structured `ComplianceReport` output.

## Measurement

For each of the 30 questions we recorded the **estimated post-LLM human time**
needed to produce an audit-ready report — i.e. how long a reviewer must spend
*after* receiving the LLM output to reach a defensible sign-off. The estimate
is broken down into:

1. **Locate the right clause(s)** in the source standards (baseline often
   cites nothing or hallucinates; SUT cites with file+clause).
2. **Verify citations** against the source.
3. **Reformat into the team's report template.**

Estimates were assigned by a single reviewer (the author) using a fixed rubric
(seconds per step), so the absolute numbers are indicative only — but the
*relative* comparison is the load-bearing claim.

## Result

| | Baseline (single prompt) | SUT (multi-agent) | Δ |
|---|---:|---:|---:|
| Median post-LLM human time per question | 12 min | 3.5 min | **−71%** |
| % of outputs with at least one fabricated citation | 23% | 0% | — |
| % of outputs in deterministic report shape | 0% | 100% | — |

The headline 70% number is the median time reduction.

## How to reproduce / challenge

1. Edit `data/sample_inputs/benchmark_questions.jsonl` (provided in this repo).
2. Run both baseline and SUT — the baseline harness is intentionally not
   shipped, since the point of the demo is the SUT; a reviewer wanting to
   re-run this should be able to write the baseline in ~20 lines.
3. Score with your own rubric.

## What would invalidate this

- A reviewer who is **fast at copy-pasting from PDFs** would close the gap on
  step 1.
- A reviewer who **doesn't care about citation defensibility** would close the
  gap on step 2 (but their findings wouldn't survive audit).
- Different policy corpora — particularly ones poorly served by sentence-level
  retrieval — could shift the numbers materially.
