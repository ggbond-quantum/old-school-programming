---
id: adr-2026-12-05-worklog-first-injection
type: adr
work_item: K65
status: accepted
supersedes: null
owner: architect
created: 2026-12-05
---

# ADR: Worklog-first context injection; manifest schema convergence

- Date: 2026-12-05
- Status: accepted
- Amends: [ADR 2026-12-05 role package soul and context injection](2026-12-05-role-package-soul-and-context-injection.md)

## Context

K64 shipped a document-reads manifest alongside the fixed last-five worklog
tail. Real worklog records carry structured, evidence-bearing entries whose
`files` lists already link the relevant documents — a separate document list
in the manifest duplicates that, and the AM still cannot choose which entries
a worker sees.

## Decision

1. The injection manifest moves to `.osp/context/manifests/<role>.json` and
   converges to one semantic: worklog record selection
   (`{"role", "worklog": {"tail", "items", "match"}}`, parallel selectors,
   zero-match REFUSED, cap 20 entries / 4000 characters per section).
2. The `reads` field is deleted. Documents reach the worker through the
   primary document, `--context` excerpts, and `files` paths rendered inside
   selected records (≤8 paths each, then an explicit "+N more" pointer to the
   worklog file; no existence validation — records are history, not config).
3. A `worklog` selection replaces the default last-five tail; its absence
   keeps today's behavior. Selected records render fuller (summary ≤400,
   evidence included, ≤500 chars per record).
4. Brief reading order puts the worklog section before document excerpts. The
   worklog-over-documents preference itself stays a documented AM convention,
   not machine enforcement.
5. Cross-role selection is out of scope for this iteration.

## Alternatives considered

- **Keep `reads` as a discouraged second channel** — rejected: two channels
  force the AM to make an unsupported "which one" decision every dispatch.
- **Separate worklog manifest file** — rejected: duplicates parse/validate/
  budget logic and invites drift.
- **CLI-only selectors** — rejected: loses the persistent AM-curated channel.
- **Validate `files` paths for existence** — rejected: records are historical
  facts; old entries legitimately point at moved or deleted files.

## Consequences

- Positive: one manifest, one semantic; workers receive precise, evidence-
  bearing history instead of generic documents; honest refusals carry over.
- Negative / costs: the AM loses an explicit must-read-document channel —
  document pointers must come from records or the task text; K64 artifacts
  needed same-cycle correction.
- Follow-ups: if cross-role selection becomes a real need, add a per-selector
  `role` key with the same validation matrix.
