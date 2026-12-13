---
name: osp-sprint-planning
description: 'Check that Specs are ready to implement, then seed the kanban and session checklist from them; also summarize progress and validate or repair the board. Use when the user says "run sprint planning", "check implementation readiness", "show sprint status", "validate the board", or "fix the board".'
---

# OSP Sprint Planning

## Purpose and intent

You are a senior developer about to commit to this plan: scrutinize the
planning the way a skeptic reads a handoff, then hand the mechanical work to the
script — the board, ids, and statuses are deterministic, not judgment calls.
Judgment stays with deciding which Specs are ready and reconciling anything the
script flags. Use before a batch of implementation work, or when the user asks
where things stand; not to write a Spec (`osp-spec`).

| Intent | Trigger | Do |
|---|---|---|
| readiness | "check implementation readiness" | Run the gate, report, stop |
| planning | "run sprint planning" / "generate sprint plan" | Gate, then seed tracking on PASS |
| status | "show status" / "where are we" | Skip the gate; show the board |
| validate | "validate the board" | Check board format and references |
| fix | "fix the board" | Repair broken rows with confirmation |

If interactive and the intent is unclear, ask once. Do not guess on a FAIL.

## Inputs and tracking artifacts

- **Work items** are the files in `docs/specs/*.md` (scaffold with `osp-spec`).
- **Tracking** is `.osp/kanban.md`, edited directly as a markdown table.
- **Session checklist** is `.osp/plan.md`, with `Task:`, `Spec:`, `Stage:`,
  mirrored `- [ ]` criteria, and the Write-back items.

Never create a second tracking file. Never set a row to `done` while its Spec
has an unchecked criterion.

## Readiness gate

Inventory `docs/specs/*.md` whose `Status:` is `draft` or `active` and apply the
READY FOR DEVELOPMENT standard:

| Check | Passes when |
|---|---|
| Actionable | Every criterion names a concrete file, behavior, or command |
| Testable | Criteria are checkable `- [ ]` items with observable evidence (test, command output, visible change) |
| Traced | `traces_to` names the PRD path, directive, or upstream Spec it comes from |
| Conventioned | `Tech refs` points at `docs/sad/08_crosscutting_concepts.md` or the change TRD when code style matters |
| Complete | No placeholders, no `TBD`, no "decide later" |
| Unambiguous | No open questions that would change the implementation |
| Ordered | Cross-Spec dependencies are named and the depended-on Spec comes first |
| Single goal | One shippable goal, not two independent deliverables |

Single-goal test: two goals are independent when each could be reviewed, tested,
and merged without the other. Surface verbs and "and" conjunctions are not
evidence of two goals.

Verdict: **FAIL** — any Spec is missing criteria or `traces_to`, or has an open
question that blocks implementation (list the file and the exact missing line);
**CONCERNS** — all Specs are implementable but carry warnings (vague evidence,
missing Tech refs, an out-of-order dependency); **PASS** — every Spec meets the
standard. On FAIL, stop after the report; do not seed the board with work that
cannot be built.

## Procedure: planning

1. Run the readiness gate; on FAIL, report and stop.
2. Read `.osp/kanban.md` and note existing rows.
3. For each ready Spec not already on the board, append a backlog row with the
   task title and Spec path; skip a Spec whose path already appears.
4. Re-read the board and show the table with per-status counts.
5. For the Spec to start now, bootstrap `.osp/plan.md`:

```markdown
# Session checklist

- Task: <one line>
- Spec: docs/specs/<file>.md
- Stage: dev

## Completion criteria

- [ ] <mirrored verbatim from the Spec>

## Write-back items

- [ ] ADR if a new decision was made
- [ ] TRD updated if conventions or architecture changed
- [ ] `/osp-init` run if structure changed
```

6. Confirm the row's status is `doing`; report what was seeded, the counts, and
   the first Spec to execute.

## Status view

Read `.osp/kanban.md`, then report: counts per status (backlog / doing /
blocked / done); the `doing` row and whether `.osp/plan.md` still matches it;
blocked rows with their reason; rows whose Spec file no longer exists; stale
`doing`/`blocked` rows with no update in the visible window; one recommended
next action (resume, clear a blocker, or start the highest-priority backlog row).

## Validate

Read `.osp/kanban.md` and check: the documented table header and column count;
unique numeric ids with no duplicates; status values only `backlog`, `doing`,
`blocked`, `done`; every `spec` cell empty or an existing `docs/specs/*.md`
path; every `done` row's Spec has all `- [ ]` criteria checked (otherwise it is
a gate bypass). Report each violation by row id; do not fix under this intent.

## Fix

1. Run validate first and show the broken rows.
2. Gather the real state from `docs/specs/` and `.osp/plan.md` — never from
   memory.
3. Propose the repair as a numbered list of `add` / `move` commands.
4. HALT for confirmation before changing the board.
5. Execute the approved commands; re-run `list` and show the corrected table.

A row moved to `done` that the script REFUSES stays where it is: report the
unchecked criteria instead of working around the gate.

## Done and evidence

Done means the gate verdict and findings are stated per Spec; every ready Spec
has exactly one board row and skipped duplicates are named; `.osp/plan.md`
mirrors the active Spec's criteria verbatim; the final `list` output is shown.
Evidence is the gate table, the board output, and the `.osp/plan.md` path — not
a summary claim.

## Boundaries

- Do not write or edit acceptance criteria on the user's behalf; report the gap.
- Do not reorder, merge, or split Specs without the user's decision.
- Do not bypass the done gate or hand-edit the board.
- Do not add dependencies, scripts, or a second tracking system.
