# OSP Workflow Protocol

Shared contracts for every OSP route. This directory is a shared-contract
document directory, not a registered skill; the four workflow skills load it by
path ([ADR 2026-12-11](../../docs/adr/2026-12-11-demote-osp-workflow-to-contract-directory.md)).
Route files define the stages; this file defines the shared pipeline and the
merge/writeback/done gates.

One theme per file
([ADR 2026-12-16](../../docs/adr/2026-12-16-osp-workflow-theme-reorganization.md));
the sibling contracts:

| Theme | File |
|---|---|
| Document system and the per-type document tiers | `doc-system.md` |
| Task handoff and dispatch: Orca adapter, placement self-check, stage handoff, handoff budget, worker order, presentation, triggers, size-history switching | `dispatch.md` |
| Git commit gate and commit norms: commit request/flow, worklog timing, commit messages, stage PR, state commits, branch model, merge queue | `delivery-git.md` |
| Review contract: timing and depth, per-type review matrices, severity, reviewer artifacts | `review.md` |
| Worklog record contract | `worklog.md` |
| Teaching norms | `teaching.md` |
| Collaboration method | `roundtable.md` |

Type-owned rules keep their owner; this file only points at them: the T-large
refactor lane stages and gates live in `../osp-refactor/references/tlarge-lane.md` and the
Feature/Bug refactor routes carry only their framing deltas; Experiment
checks/freeze and Experiment child handoffs in `../osp-experiment/SKILL.md`; P0
containment and Bug child handoffs in `../osp-bug/SKILL.md`.

## Shared stage pipeline

The four type workflows (`osp-feature`, `osp-bug`, `osp-experiment`, `osp-mvp`)
run this pipeline. Every workflow starts with `/osp-triage`; the type -> workflow
table and size rubrics live in `osp-triage`. Route files own the type-specific
stage tables; the numbered gates below are shared.

0. **Load the route lead** — read `SOUL.md`, then `SKILL.md`. The router (`am`)
   runs intake and hands the item to the worker lead (`pm`). The Orca adapter
   (`dispatch.md`) is the only multi-agent transport.
0a. **Watchdog** — `/osp-watchdog` before dispatch and at each checkpoint.
0b. **Triggers** — drain `route=am|ticket` from `.osp/triggers.jsonl` with
    `osp_trigger.py list`; route each one before new work.
1. **Intake** — triage records type, family, size, decision class, attention
    budget, links, and capabilities; create `K<n>` and move it to `doing`.
2. **Framing** — the client confirms problem, boundaries, and acceptance at the
    framing gate: at least one recorded grill round (or an inherited parent
    framing `D<n>`) and a closed eight-category census. Delivery specialists do
    not open a client channel; their questions go through the PM.
3. **Specify** — the worker lead writes the requirement artifact (PRD overview
    and current phase document for T-large; the Spec at every other tier) with
    checkable `- [ ]` criteria.
4. **Session checklist and board** — refresh `.osp/plan.md` with Task / Spec /
    Board / Stage / Type / Owner / Attention budget, mirror the
    criteria, and keep `.osp/state.md` and the board row in step.
5. **Role cast** — read `roles/<id>/SOUL.md` and `SKILL.md` from the OSP bundle
    in that order for every specialist under consideration; a host project does
    not need a project-level `roles/` directory. Never dispatch a role you have
    not read. During implementation, wake `ui-designer` when the request touches
    user interfaces, 3D modeling, or game assets.
6. **Capability routing** — read `.osp/capabilities.md` and match the task by
    name/description, preferring an MCP, then a functionally non-overlapping
    plugin or skill, then the OSP fallback; record the choice in `.osp/plan.md`.
    A missing required capability is `BLOCKED: missing <capability>`. The query
    command and the `capability`/`tool`/`fallback`/`required|optional` fields are
    owned by `skills/osp-triage/SKILL.md` step 6; Serena is optional
    (`skills/serena/SKILL.md`, fallback: file reads + grep).
7. **Dispatch** — Orca handoff with exactly two links (router -> PM,
    PM -> specialist); one delivery work item = one branch = one worktree; a
    failed handoff stops the item; the sender must never start a worker.
8. **Execute** — architecture or algorithm designer -> `engineer` (TDD, RED ->
    GREEN) -> independent `reviewer`; a T-large Feature/Bug uses the behavior
    baseline for its structural batches, and the final behavior/fix tickets use
    RED/GREEN. The decomposition decision belongs to `osp-tickets`
    (`../osp-tickets/SKILL.md`): the PM runs it before the implement dispatch.
    Workers produce files and evidence; they never commit.
9. **Review** — the reviewer verifies the worktree against the requirement
    commit, the Spec criteria, and the evidence; the worker lead does no
    self-review.
10. **Commit batch** — the requirement artifact is committed first; after a
    passing review the worker lead commits architecture documents,
    implementation documents, code, then `.osp/` worklogs/board (the delivery
    worklog records and `done=` notes are auto-derived by post-commit; the
    state commit only batches them).
11. **Merge** — the `osp-pr` merge recipe (`../osp-pr/references/merge.md`):
    gate check, mandatory merge ticket, client
    approval, local `--no-ff` merge.
12. **Accept** — reviewer evidence gate plus the client acceptance gate, per the
    type matrix.
13. **Writeback and close** — update the primary document and the docs index;
    delivery worklog records are already derived by the commit gate (decision
    records go through `scripts/osp_events.py`); check off every criterion;
    the board row moves to `done` only when the gates pass.
14. **Report** — item, commit hashes, worklog paths, attention touches used
    versus budget, remaining risks.
15. **Never argue with the evidence gate** — finish the unchecked criteria or
    mark stale ones updated; never bypass.

## Merge and accept

Order: review gate -> commit batch -> worker-lead done signal -> merge+accept
ticket -> merge -> writeback -> close. One merge+accept ticket; the client
approves both in one checkpoint, then the router merges the parent branch.
Preconditions and gate commands: `skills/osp-pr/references/merge.md`.
T-small may batch framing into the same checkpoint; T-medium/T-large keep
framing separate. A Bug shares merge and acceptance in one ticket at every tier;
T-small Bugs may batch framing, merge, and acceptance. Never auto-merge; silence
blocks.

## Writeback and close

The writeback set (change TRD links, SAD views/decision log, CONTEXT,
README/module map, docs index rebuild, stale-reference sweep) is owned by
`osp-propagate`; a new decision becomes an ADR first, never an in-place rewrite
of a decided document. Close only after merge + acceptance + writeback, with no
open High/Medium; the board row moves to `done` only when the gates pass.

## Done gate and parent

- Type-aware: a Feature checks its Spec criteria (a T-large Feature also checks
  the behavior baseline, the structure goal, the ticket set, and integrated
  acceptance); a Bug checks RED reproduction, GREEN regression, root cause, and
  no unrelated changes (a T-large Bug also checks the behavior baseline, the
  ticket set, the refactor lens, and integrated acceptance); an Experiment
  checks the frozen pre-registration, instrument evidence, a reproducible
  result, and the recorded verdict/finding (a child also updates its parent
  document); legacy keeps the old rule.
- Parent done = all children done + parent Spec's integration criteria checked +
  living PRD/SAD/ADR updated (plus a change TRD when a major technical route
  changed) + docs index rebuilt + client integrated acceptance + writeback. The
  router moves the row to `done` only when the gates pass. Never hand-edit the
  board.
