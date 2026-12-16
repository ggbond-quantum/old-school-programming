---
name: osp-adr
description: '[Design & refactoring] Write one ADR per non-obvious decision: context, the decision, the mandatory plain-language summary, alternatives, and consequences; supersede, never edit. Not for the SAD, a change TRD, or a Spec.'
---

# OSP ADR

One decision per file, frozen once accepted.

## Trigger

- A one-way door, a public contract change, or a non-obvious trade-off the
  client decides from the plain-language summary.
- Not for a reversible choice the worklog records, design detail (SAD),
  per-change constraints (TRD), or acceptance (Spec).

## Procedure

1. Confirm a decision exists; reversible and obvious → worklog, stop.
2. Name `docs/adr/<yyyy-mm-dd>-<slug>.md`; scaffold from `templates/adr/`.
3. Context with reachable evidence (paths, numbers, commits, the client's
   words); the decision in one or two imperative sentences.
4. The mandatory plain-language summary (≤150 words): why, what changes,
   what it costs.
5. Alternatives and why each lost; what it buys, costs, and what must follow.
6. Status `proposed`; the client decides from the summary; `accepted` only
   after approval. Never edit an accepted ADR — a later change writes a new
   ADR with `supersedes`.
7. Hand to `osp-doc-review`: summary present and honest, no open Blocker or
   High.

## Gates

- Shared stage, evidence, review, and commit gates: `../osp-workflow/protocol.md`.
- Document-system contract: `../osp-workflow/doc-system.md`.
- One decision, four sections plus the plain-language summary; status
  `proposed → accepted | superseded`; supersede links bidirectional.
- Done evidence: file, status, summary, supersede links, review verdict.

## Stop

- Two decisions in one file: split it.
- A summary hiding the cost: rewrite it; the client cannot decide from it.
- A revision to an accepted ADR: write a superseding ADR.
- No SAD detail, TRD requirements, Spec criteria, or invented market or
  benchmark facts; never self-accept.