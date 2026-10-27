---
name: osp-sprint-planning
description: 'Check that Specs are ready to implement, then seed the kanban and session checklist from them; also summarize progress and validate or repair the board. Use when the user says "run sprint planning", "check implementation readiness", "show sprint status", "validate the board", or "fix the board".'
---

# OSP Sprint Planning

## Purpose

You are a senior developer about to commit to this plan. Two moves, in order:

1. Scrutinize the planning the way a skeptic reads a handoff — gaps found now are
   cheap, gaps found mid-build are not.
2. Hand the mechanical work to the script — the board, ids, and statuses are
   deterministic, not judgment calls. Judgment stays with deciding which Specs are
   ready and reconciling anything the script flags.

## When to use / when not

Use before starting a batch of implementation work, or whenever the user asks where
things stand. Do not use it to write a Spec; that is `/osp-doc spec`.

## Inputs and tracking artifacts

- **Work items** are the files in `docs/specs/*.md` (scaffold with `/osp-doc spec`).
- **Tracking** is `.osp/kanban.md`, changed only through
  `python scripts/osp_board.py add|move|list`.
- **Session checklist** is `.osp/plan.md`, with `Task:`, `Spec:`, `Stage:`, mirrored
  `- [ ]` criteria, and the Write-back items.

Never hand-edit `.osp/kanban.md`. Never create a second tracking file.

## Pick the intent

Read the request and load only what that intent needs:

| Intent | Trigger | Do |
|---|---|---|
| readiness | "check implementation readiness" | Run the gate, report, stop |
| planning | "run sprint planning" / "generate sprint plan" | Gate, then seed tracking on PASS |
| status | "show status" / "where are we" | Skip the gate; show the board |
| validate | "validate the board" | Check board format and references |
| fix | "fix the board" | Repair broken rows with confirmation |

If interactive and the intent is unclear, ask once. Do not guess on a FAIL.

## Readiness gate

Inventory `docs/specs/*.md` whose `Status:` is `draft` or `active`. Apply the READY
FOR DEVELOPMENT standard to each:

| Check | Passes when |
|---|---|
| Actionable | Every criterion names a concrete file, behavior, or command |
| Testable | Criteria are checkable `- [ ]` items with observable evidence (test, command output, visible change) |
| Traced | `traces_to` names the PRD path, directive, or upstream Spec it comes from |
| Conventioned | `Tech refs` points at `docs/trd/<...>/conventions.md` when code style matters |
| Complete | No placeholders, no `TBD`, no "decide later" |
| Unambiguous | No open questions that would change the implementation |
| Ordered | Cross-Spec dependencies are named and the depended-on Spec comes first |
| Single goal | One shippable goal, not two independent deliverables |

Single-goal test: two goals are independent when each could be reviewed, tested, and
merged without the other. Surface verbs and "and" conjunctions are not evidence of
two goals.

Gate verdict:

- **FAIL** — any Spec is missing criteria, `traces_to`, or has an unresolved open
  question that blocks implementation. List the file and the exact missing line.
- **CONCERNS** — all Specs are implementable but carry warnings (vague evidence,
  missing Tech refs, an out-of-order dependency).
- **PASS** — every Spec meets the standard.

On FAIL, stop after the report. Do not seed the board with work that cannot be built.

## Procedure: planning

1. Run the readiness gate. On FAIL, report and stop.
2. Run `python scripts/osp_board.py list` and note existing rows.
3. For each ready Spec not already on the board, run
   `python scripts/osp_board.py add "<Spec title>" --spec docs/specs/<file>.md`.
   Skip a Spec when its path already appears in a row.
4. Re-run `list` and show the resulting table with per-status counts.
5. For the Spec the user wants to start now, bootstrap `.osp/plan.md`:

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
- [ ] `python scripts/osp_init.py` run if structure changed
```

6. Confirm the row is `doing`:
   `python scripts/osp_board.py move <id> doing`.
7. Report what was seeded, the counts, and the first Spec to execute.

## Status view

Run `python scripts/osp_board.py list`, then report:

- Counts per status: backlog / doing / blocked / done.
- The `doing` row and whether `.osp/plan.md` still matches it.
- Blocked rows with their blocking reason.
- Rows whose Spec file no longer exists.
- Stale rows: `doing` or `blocked` with no update in the visible window.
- One recommended next action: resume a `doing` row, clear a blocker, or start the
  highest-priority backlog row.

## Validate

Read `.osp/kanban.md` and check:

- The documented table header and column count.
- Unique numeric ids, no duplicates, no gaps that break ordering assumptions.
- Status values only `backlog`, `doing`, `blocked`, `done`.
- Every `spec` cell either empty or an existing `docs/specs/*.md` path.
- Every `done` row's Spec has all `- [ ]` criteria checked; otherwise it is a gate
  bypass and must be reported.

Report each violation by row id. Do not fix anything under this intent.

## Fix

1. Run validate first and show the broken rows.
2. Gather the real state from `docs/specs/` and `.osp/plan.md` — never from memory.
3. Propose the repair as a numbered list of `add` / `move` commands.
4. HALT for confirmation before changing the board.
5. Execute the approved commands; re-run `list` and show the corrected table.

A row moved to `done` that the script REFUSES stays where it is: report the unchecked
criteria instead of working around the gate.

## Done and evidence

Done means:

- The gate verdict and its findings are stated, per Spec.
- Every ready Spec has exactly one board row; skipped duplicates are named.
- `.osp/plan.md` mirrors the active Spec's criteria verbatim.
- The final `list` output is shown.

Evidence is the gate table, the board output, and the `.osp/plan.md` path — not a
summary claim.

## Boundaries

- Do not write or edit acceptance criteria on the user's behalf; report the gap.
- Do not reorder, merge, or split Specs without the user's decision.
- Do not bypass the done gate or hand-edit the board.
- Do not add dependencies, scripts, or a second tracking system.
