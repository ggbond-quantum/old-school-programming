---
name: osp-adr
description: '[Design & refactoring] Write one ADR per non-obvious decision: context, the decision, the mandatory plain-language summary, alternatives, and consequences; supersede, never edit. Not for the SAD, a change TRD, or a Spec.'
---

# OSP ADR

One decision per file, frozen once accepted.

## Trigger

- A one-way door, a public contract change, or a non-obvious trade-off the
  client decides from the plain-language summary.
- Not for a reversible choice the worklog can record, design detail (SAD), the
  constraints of one change (TRD), or acceptance (Spec).

## Procedure

1. Confirm a decision exists. If it is reversible and obvious, record it in the
   worklog and stop.
2. Name it `docs/adr/<yyyy-mm-dd>-<slug>.md`; scaffold from `templates/adr/`.
3. Write the context with reachable evidence (paths, numbers, commits, or the
   client's words), then the decision in one or two imperative sentences.
4. Write the mandatory plain-language summary (≤150 words): why, what changes,
   what it costs.
5. List the alternatives and why each lost; state what it buys, what it costs,
   and what must follow.
6. Set status `proposed`; the client decides from the summary; set `accepted`
   only after approval. An accepted ADR is never edited: a later change writes
   a new ADR with `supersedes`.
7. Hand it to `osp-doc-review`: the summary is present and honest, with no open
   Blocker or High.

## Gates

- Shared stage, evidence, review, and commit gates: `../osp-workflow/protocol.md`.
- Document-system rules: `../osp-workflow/doc-system.md`.
- One decision, four sections plus the plain-language summary; status follows
  `proposed → accepted | superseded`; a supersede link is bidirectional.
- Done evidence: the file, the status, the summary, the supersede links, and
  the review verdict.

## Stop

- Two decisions in one file: split it.
- A summary that hides the cost: rewrite it; the client cannot decide from it.
- A revision to an accepted ADR: write a superseding ADR instead.
- No design detail (SAD), no per-change requirements (TRD), no acceptance
  criteria (Spec), no invented market or benchmark facts; never self-accept.
