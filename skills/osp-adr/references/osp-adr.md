# OSP ADR

## Purpose

One decision per file, with the reasoning a later reader needs and a summary a
beginner can decide from. An ADR is frozen once accepted.

## When / When not

Use when a decision is a one-way door, changes a public contract, or trades off
competing qualities in a way a reasonable person could dispute; the client then
decides from the plain-language summary.

Do not use it for a reversible choice the worklog can record, for design detail
(SAD), for the constraints of one change (TRD), or for acceptance (Spec).

## Inputs

- The decision question and the evidence that forces it (scan, measurement,
  incident, or client intent).
- The alternatives that were real candidates, and why each lost.
- The affected SAD views, Specs, and work items.

## Procedure

1. Confirm a decision exists. If the choice is reversible and obvious, record it
   in the worklog and stop.
2. Name it `docs/adr/<yyyy-mm-dd>-<slug>.md` and scaffold it from
   `templates/adr/`.
3. Write the context with reachable evidence: paths, numbers, commits, or the
   client's words. No vague appeals.
4. State the decision in one or two imperative sentences.
5. Write the mandatory plain-language summary (≤150 words): why, what changes,
   what it costs.
6. List the alternatives and why each lost; write the consequences: what it
   buys, what it costs, and what must follow.
7. Set status `proposed`; the client decides from the summary; set `accepted`
   only after approval.
8. Never edit an accepted ADR. A later change writes a new ADR with
   `supersedes`, and the old one keeps its text.
9. Hand it to `osp-doc-review`: the summary is present, honest, and the decision
   has no open Blocker or High.

## Outputs

- `docs/adr/<yyyy-mm-dd>-<slug>.md`.
- The decision-ticket reference to the summary and the worklog entry.

## Gates

- One decision, four sections plus the plain-language summary.
- Status follows `proposed → accepted | superseded`; a supersede link is
  bidirectional.
- `osp-doc-review` checked the summary and found no open Blocker or High.

## Failure and stop rules

- Two decisions in one file: split it.
- A summary that hides the cost: rewrite it; the client cannot decide from it.
- A revision to an accepted ADR: write a superseding ADR instead.

## Done and evidence

Show the file, the status, the summary, the supersede links, and the review
verdict.

## Boundaries

- No design detail (SAD), no per-change requirements (TRD), no acceptance
  criteria (Spec), no invented market or benchmark facts.
