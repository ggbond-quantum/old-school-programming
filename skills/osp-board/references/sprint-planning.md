# OSP Sprint Planning

Scrutinize the plan like a skeptic; the script owns board, ids, and statuses.
Judgment stays with readiness and reconciling flags. Use before a batch of implementation work or for a status
question; not to write a Spec (`osp-spec`).

| Intent | Trigger | Do |
|---|---|---|
| readiness | "check implementation readiness" | Run the gate, report, stop |
| planning | "run sprint planning" / "generate sprint plan" | Gate, then seed tracking on PASS |
| status | "show status" / "where are we" | Skip the gate; show the board |
| validate | "validate the board" | Check board format and references |
| fix | "fix the board" | Repair broken rows with confirmation |

If interactive and the intent is unclear, ask once; never guess on a FAIL.

## Inputs

- Work items: `docs/specs/*.md` (scaffold with `osp-spec`).
- Tracking: `.osp/kanban.md`, a markdown table edited directly.
- Session checklist: `.osp/plan.md` with `Task:`, `Spec:`, `Stage:`, mirrored
  `- [ ]` criteria, and Write-back items.

Never create a second tracking file or mark a row `done` while its Spec has an
unchecked criterion.

## Readiness gate

Inventory `docs/specs/*.md` with `Status:` `draft` or `active`; apply READY FOR
DEVELOPMENT:

| Check | Passes when |
|---|---|
| Actionable | Every criterion names a concrete file, behavior, or command |
| Testable | Checkable `- [ ]` items with observable evidence (test, command output, visible change) |
| Traced | `traces_to` names the PRD path, directive, or upstream Spec |
| Conventioned | `Tech refs` points at `docs/sad/08_crosscutting_concepts.md` or the change TRD when code style matters |
| Complete | No placeholders, no `TBD`, no "decide later" |
| Unambiguous | No open questions that would change the implementation |
| Ordered | Cross-Spec dependencies named; the depended-on Spec comes first |
| Single goal | One shippable goal, not two independent deliverables |

Two goals are independent when each could be reviewed, tested, and merged
without the other; verbs and "and" are not evidence of two goals.

Verdict: **FAIL** — a Spec lacks criteria or `traces_to`, or an open question
blocks implementation (name the file and missing line); **CONCERNS** —
implementable with warnings (vague evidence, missing Tech refs, out-of-order
dependency); **PASS** — every Spec meets the standard.

## Planning

1. Run the gate; on FAIL, report and stop.
2. Read `.osp/kanban.md`; for each ready Spec not on the board, append a backlog
   row (task title + Spec path).
3. Re-read the board; show the table with per-status counts.
4. Bootstrap `.osp/plan.md` for the Spec to start now:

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

5. Confirm the row is `doing`; report what was seeded, the counts, and the first
   Spec to execute.

## Status

From `.osp/kanban.md`: per-status counts; the `doing` row and whether
`.osp/plan.md` matches it; blocked rows with reasons; rows whose Spec file is
gone; stale `doing`/`blocked` rows; one recommended next action.

## Validate

Check the board: documented header and column count; unique numeric ids; status
only `backlog`/`doing`/`blocked`/`done`; `spec` cells empty or existing
`docs/specs/*.md` paths; every `done` row's Spec fully checked (else a gate
bypass). Report violations by row id; do not fix under this intent.

## Fix

1. Validate first; show the broken rows.
2. Gather real state from `docs/specs/` and `.osp/plan.md`, never memory.
3. Propose repairs as numbered `add` / `move` commands; HALT for confirmation.
4. Execute approved commands; re-run `list` and show the corrected table.

A row the script REFUSES to move to `done` stays put: report the unchecked
criteria instead of working around the gate.

## Done and boundaries

Evidence: the gate table per Spec, the board output, the `.osp/plan.md` path.
Every ready Spec has exactly one row; duplicates named; criteria mirror
verbatim; final `list` shown. Do not write acceptance criteria,
reorder/merge/split Specs without the user's decision, bypass the done gate,
hand-edit the board, or add a second tracking system.