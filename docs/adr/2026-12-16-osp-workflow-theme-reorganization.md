---
id: adr-2026-12-16-osp-workflow-theme-reorganization
type: adr
work_item: null
status: accepted
supersedes: null
owner: client
created: 2026-12-16
---

# ADR: Reorganize osp-workflow into one file per contract theme

- Date: 2026-12-16
- Status: accepted (client decision 2026-12-16)
- Related: [ADR 2026-12-11 demote osp-workflow to contract directory](2026-12-11-demote-osp-workflow-to-contract-directory.md) (the contract directory it created is reorganized here; its ownership decisions stand), [ADR 2026-12-07](2026-12-07-skill-surface-and-external-tool-boundary.md) decision 1 and [ADR 2026-12-11 one owner per rule](2026-12-11-one-owner-per-rule-summaries.md) (motivate this ADR), [ADR 2026-12-16 osp-tickets](2026-12-16-osp-tickets-decomposition-skill.md) (resolves its follow-up on the orca-adapter / protocol duplication)

## Context

`skills/osp-workflow/` is the shared contract directory every lead and route
loads. Today `protocol.md` alone is 605 of the directory's ~1030 lines and
mixes eight concerns: stage pipeline, document tiers, review matrices, commit
and branch mechanics, T-large lane gates, type-specific rules, role duties,
and events/channels. `orca-adapter.md` repeats four protocol sections
(placement, handoffs, presentation, triggers). Role-duty prose (router and
worker-lead paragraphs, presentation detail, the worklog lead checklist)
duplicates the `roles/` packages, against one-owner-per-rule. The directory
is hard to load selectively: a worker that needs only the commit gate reads
605 lines.

## Decision

1. **One theme, one file.** The directory becomes eight theme files plus the
   README index: `doc-system.md` (document system), `dispatch.md` (task
   handoff and dispatch, new), `delivery-git.md` (commit gate and commit
   norms, new), `review.md` (review contract, new), `protocol.md` (stage
   pipeline and gates only; the name stays to keep existing pointers valid),
   `teaching.md`, `roundtable.md`, `osp-worklog.md`.
2. **Fold orca-adapter into dispatch.** `orca-adapter.md` is deleted; its
   placement, handoff, event, presentation, and prohibition rules merge into
   `dispatch.md` with the duplicated protocol wording deduplicated. Orca
   stays the only multi-agent adapter (ADR 2026-12-12 unchanged).
3. **No role-duty detail in osp-workflow.** The contract keeps assignment
   lines only: the router (AM) owns type and size grading and intake; the
   worker lead (PM) executes the route and is the delivery commit actor.
   Duty prose moves to `roles/am/` and `roles/pm/`; the worklog lead
   checklist moves to the lead role packages.
4. **Type- and lane-specific execution rules return to their owners.**
   T-large lane gates move to the two refactor routes (a pointer stays in
   `protocol.md`); Experiment checks/freeze to `osp-experiment`; P0
   containment and Bug/Experiment child handoffs to `osp-bug` /
   `osp-experiment`. Size rubrics stay in `osp-triage`.
5. **Behavior-preserving reorganization.** No gate, budget, hard rule, or
   ownership semantics change; every rule keeps exactly one owner. The
   worklog file loses its skill-era front-matter and "this skill" wording.
   Frozen documents (accepted ADRs/Specs, worklogs) are never edited; only
   living files take new pointers.

## Plain-language summary (mandatory, ≤ 150 words)

The shared rulebook that every bot loads has grown into one 600-line file
mixing eight different subjects, plus a small adapter file that repeats four
of its sections. This decision splits the rulebook by subject: one file each
for documents, task handoff, git commits, review, the stage pipeline,
teaching style, roundtables, and worklogs. The adapter file merges into task
handoff and disappears. Detailed job descriptions of specific bots move back
to their own role packages; the shared rulebook keeps only who-is-responsible
lines. Rules about large-refactor lanes and specific work types move to the
routes and skills that run them. Nothing about how work is gated, budgeted,
or committed changes — the same rules simply live in smaller, subject-named
files, so a bot reads only the subject it needs.

## Alternatives considered

- Keep one big protocol.md and add a table of contents — rejected: selective
  loading stays impossible; duplication with orca-adapter and roles/ remains.
- Rename protocol.md to pipeline.md — rejected for now: ~70 living references
  point at protocol.md; keeping the name avoids a churn wave with no semantic
  gain. The narrowed scope is documented in the README ownership map.
- Move review matrices into the type skills — rejected: the matrices are
  cross-type shared policy consumed by both review skills; splitting them
  would create three owners for one timing rule.

## Consequences

- Positive: selective loading per subject; orca-adapter/protocol duplication
  gone; role duties single-owned in roles/; protocol.md drops from 605 to
  roughly 150 lines.
- Negative / costs: ~70 references in living files (skills, roles, tests,
  script message strings) need re-pointing; pinned tests must be updated;
  one ADR + Spec cycle before edits.
- Follow-ups: implement per
  `docs/specs/2026-12-16-osp-workflow-theme-reorganization.md` after client
  acceptance; write back SAD 05/09/12, the decision log, and the docs index.