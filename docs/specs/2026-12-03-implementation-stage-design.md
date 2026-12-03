---
id: spec-2026-12-03-implementation-stage-design
type: spec
work_item: K48
status: satisfied
supersedes: null
owner: engineer
created: 2026-12-03
---

# Spec: Implementation Stage — Build, Spec Frontier, TDD, Wizard

- Date: 2026-12-03
- Status: satisfied
- traces_to: TRD [02](../trd/2026-12-02-super-agent-workflow/02-lifecycle-and-gates.md) / [04](../trd/2026-12-02-super-agent-workflow/04-execution-and-orca.md); ADR [Feature route structure](../adr/2026-12-02-feature-route-structure.md)
- Tech refs: `skills/osp-build/`, `skills/osp-dispatch/`, `skills/osp-merge/`, `skills/osp-workflow/routes/feature-*.md`

## Background

The Feature route now has problem definition and architecture design. The next
stage turns the Spec or a ticket graph into working, reviewed code. The existing
`osp-build` already covers Spec routing, readiness, red-green, verification, and
review. This design folds in the strongest parts of BMAD `bmad-build` /
`bmad-build-auto` (later the `bmad-loop` module) and matt `implement`,
`implement-spec`, `tdd`, and `wizard`:

- smallest safe route (one-shot or full plan);
- a task graph with a frontier, not a step list;
- clean-context implementers and independent review;
- TDD at pre-agreed public seams;
- an explicit `built`/`blocked` stop, never self-accepted `done`;
- a wizard for human-only steps.

## Decision summary

| # | Decision |
|---|---|
| 1 | Keep `osp-build` as the single-Spec/single-change entry; add `osp-implement-spec`, `osp-tdd`, and `osp-wizard`. The unattended loop reuses `osp-dispatch` + `osp-implement-spec`; no `osp-build-auto`. |
| 2 | `osp-build` handles one Spec/change; `osp-implement-spec` handles a multi-ticket task graph and can call `osp-build` per ticket or use implementer subagents; `osp-tdd` is shared reference. |
| 3 | Layered subagents: L0 uses exploration and independent-review subagents always, implementation subagents only for bounded sequential tickets; L1 uses `osp-dispatch` worktrees for parallel implementers; no subagent capability degrades to the main agent. |
| 4 | `osp-tdd` is a new shared reference: public seams, anti-patterns, vertical slices, red-green rules. |
| 5 | Implementation ends at `review`/`built`, never `done`; review, merge, and acceptance close the work item. |
| 6 | Two plan routes: one-shot (≤100 LOC, ≤5 simple files) with a compact plan and no separate approval gate; full (otherwise) with a written plan and approval. The Spec readiness gate always applies. |
| 7 | `osp-wizard` runs only for human-only steps; deferred findings go to the board backlog or the Spec's deferred list, not into the current change. |

## Implementation principles

| # | Principle | Source |
|---|---|---|
| 1 | **Spec/ticket before code**: the Spec is the sole source of scope and acceptance; a ticket graph carries `blocked_by`, not a step list. | OSP + matt implement-spec |
| 2 | **Smallest safe route**: one-shot for small changes, full plan for the rest; do not manufacture ceremony. | BMAD bmad-build |
| 3 | **Plan approval for full work**: full route approves the plan before code; intent gaps are numbered questions with options, never guesses. | BMAD bmad-build |
| 4 | **TDD at pre-agreed public seams**: red before green; vertical slices; no implementation-coupled, tautological, or horizontal-slicing tests; refactoring is outside the loop. | matt tdd |
| 5 | **Clean-context execution**: an implementer reads only the plan and linked docs; communication uses context pointers, not duplicated context; one writer per workspace. | matt implement-spec + BMAD |
| 6 | **Independent review and triage**: in-change issues are fixed now; pre-existing/out-of-scope findings are deferred; a review that finds a plan flaw returns to the plan. | BMAD bmad-build |
| 7 | **Evidence before done**: typecheck and single-file tests regularly, the full suite at the end; a criterion-to-evidence table; skipped/filtered tests count as missing; never edit an expectation to match the code. | OSP + matt implement |
| 8 | **Stop at `built`/`review`, never `done`**: acceptance is a separate human gate; unattended runs stop at `built` or `blocked`. | BMAD bmad-build / auto |
| 9 | **Unattended is bounded**: one ticket per run, no self-selected backlog, clean tree, local commit, no push, skip human-step tickets, pause at checkpoints. | BMAD build-auto / loop |
| 10 | **Human-only steps become a wizard**: staged instructions, captured values, `.env`/secret writes, confirmation before irreversible actions, static verification. | matt wizard |
| 11 | **Old-school rules unchanged**: small runnable steps, explain what/why/observable, one error at a time, no refactoring while red, no speculative abstraction, no unrequested dependencies. | OSP |
| 12 | **Right-size by tier/route**: T-small may use one-shot; T-medium/T-large use full plans or child tickets. | OSP workflow |

## Skill split

### `osp-build` (enhanced)

Single Spec or single change, interactive.

- Keeps the existing Spec routing, readiness gate, single-goal test, baseline
  recording, `.osp/plan.md`, board row, old-school rules, hook blocks, and
  failure strategies.
- Adds:
  - one-shot vs full route sizing after readiness;
  - full-route plan approval (one-shot uses a compact plan, no separate gate);
  - `osp-tdd` as the test reference and pre-agreed seams;
  - a self-review plus independent review subagent;
  - triage: fix in-change, defer pre-existing, return plan flaws to the plan;
  - terminal `built`/`review`, never `done`;
  - `osp-wizard` when a human-only step blocks progress;
  - subagent execution with a main-agent fallback.
- The Spec remains the sole source of scope and acceptance; the board row moves
  to `review` at close.

### `osp-implement-spec` (new)

A Spec with a multi-ticket task graph.

- Reads the Spec and tickets; builds the `blocked_by` graph and the ready
  frontier.
- Communication uses context pointers: Spec, tickets, research notes, previous
  commits. Do not paste what a pointer can carry.
- Execution:
  - L0: sequential implementer subagents in the same workspace, one writer;
  - L1: `osp-dispatch` creates a worktree per ticket, implementers run in
    parallel, `osp-merge` integrates;
  - no subagent capability: the main agent implements sequentially.
- Bounded implementer brief: files to read, files to change, acceptance
  criteria, forbidden actions.
- After each ticket: verify, review, merge into the parent branch, recompute the
  frontier, and start newly ready tickets.
- End: all tickets complete, review converged, board `review`/`built`; never
  `done`, never push.

### `osp-tdd` (new)

Shared test reference for `osp-build` and `osp-implement-spec`.

- Tests verify behavior through public interfaces, not implementation details.
- Test only at pre-agreed seams; write down the seams and confirm them first.
- Anti-patterns: implementation-coupled, tautological, horizontal slicing.
- Vertical slices: one test → one implementation → repeat; each test is a
  tracer bullet.
- Red before green; one slice at a time; refactoring belongs to review.
- Read `docs/CONTEXT.md` and the ADRs in the area before writing tests.

### `osp-wizard` (new)

Human-only setup, migration, or cutover steps.

- Scope the stages, the captured values, where each value is written, and
  whether it is secret.
- Map each stage to concrete instructions; never invent UI paths or commands.
- Generate a bash wizard from the template; keep the library above `STAGES`
  untouched.
- Ephemeral by default; commit only for a repeatable setup path and link it from
  the README.
- Verify with `bash -n` and `shellcheck` when available; do not run it
  end-to-end.
- No new durable document.

### `osp-dispatch` / `osp-merge` (unchanged)

L1 worker/worktree placement and integration. No `osp-build-auto`; the
unattended behavior is `osp-implement-spec` plus these two skills.

## Stage table

| # | Stage | Owner | Artifact | Gate |
|---|---|---|---|---|
| 1 | build target | engineer | Spec / ticket target; board `doing` | Spec readiness |
| 2 | size route | engineer | one-shot or full | full plan approval |
| 3 | plan | engineer | `.osp/plan.md` mirror; full plan has code map, design notes, acceptance | approval for full |
| 4 | implement | engineer / implementer | TDD red-green, vertical slices, per-commit requests | evidence gate |
| 5 | verify | engineer | typecheck, single-file tests, full suite, criterion-to-evidence table | all criteria |
| 6 | review | reviewer / self-review | in-change fixes; deferred list; plan-flaw loop | review converged |
| 7 | close | engineer | board `review`/`built`; worklog; Spec evidence | not `done` |

## Plan routes

| Route | Trigger | Behavior |
|---|---|---|
| One-shot | ≤100 LOC and ≤5 simple files | Compact plan in `.osp/plan.md`; implement in the same session; no separate plan-approval gate; review afterward |
| Full | >100 LOC, or >5 non-mechanical files, or a cross-module change | Written plan with code map, design notes, and acceptance; approval before code; implementation may run in a clean subagent |

The Spec readiness gate applies to both routes. A one-shot route never skips the
Spec or the evidence gate.

## Execution model

| Context | Exploration | Implementation | Review | Integration |
|---|---|---|---|---|
| L0, subagents available | Subagent | Sequential implementer subagent for a bounded ticket; one writer | Independent review subagent | Main agent applies/merges |
| L0, no subagents | Main agent | Main agent, sequential | Main agent self-review plus `osp-code-review` | Main agent |
| L1 (Orca) | Subagent / worker | `osp-dispatch` worktree per ticket; parallel | Independent review subagent | `osp-merge` |

- Bounded brief: read paths, write paths, acceptance, forbidden actions.
- Pointers over duplication: Spec, plan, tickets, research notes, commit hashes.
- No parallel writes in one workspace.
- The main agent keeps the board, commit requests, and worklog; subagents do not
  write them.

## Status and artifacts

- The Spec and `.osp/plan.md` are the build plan; do not add a second plan file.
- Deferred findings go to the board backlog or the Spec's deferred list.
- Terminal state: board `review` (or `built` in the plan); `done` only after the
  review, merge, and acceptance stages.
- Commit requests and worklog are written by the implementer/engineer per the
  commit protocol.

## Failure and stop rules

- Thin or missing Spec → stop and run the readiness gate; do not invent criteria.
- Test cannot go green after a genuine attempt → report the failing output and
  cause; no workaround.
- Review does not converge after five loops → stop and escalate.
- Pre-existing bug outside the change → defer to the board; do not fix it here.
- Plan flaw found in review → return to the plan, not a diff patch.
- Unattended run: `blocked` is a safety stop (intent gap, failing verification,
  review non-convergence); never mark done, never push.
- No self-selected backlog; one ticket per run.

## Tier behavior

- T-small: `osp-build`, one-shot allowed; no multi-ticket graph.
- T-medium: `osp-build`; full route when the size threshold is crossed.
- T-large child: the child K runs `feature-agile.md`; if its Spec has multiple
  tickets, `osp-implement-spec` runs the frontier. T-large itself never
  implements directly.

## Implementation outline

- New skills: `osp-implement-spec`, `osp-tdd`, `osp-wizard` (English, no Handoff).
- Enhance `osp-build`: route sizing, plan approval, review/triage, `built`
  terminal state, subagent/fallback, wizard trigger.
- Update `roles/engineer/role.toml` and `roles/engineer/SKILL.md` menus.
- Update the Feature route implement stage to name `osp-build` / `osp-tdd`
  (single K) and `osp-implement-spec` (multi-ticket Spec).
- Update `docs/README.md` reading guide and `osp-help`.
- Update `tests/test_osp_routing.py` domain-skill list; run the full suite.
- No new durable document; `osp-wizard` writes to `scripts/` only when committed.
- Rebuild the plugin after the other sessions' WIP lands.

## Design acceptance criteria

- [x] The 12 implementation principles are recorded with their sources.
- [x] The `osp-build` / `osp-implement-spec` / `osp-tdd` / `osp-wizard` split is
      explicit, including what each must not do.
- [x] The stage table and the one-shot/full plan routes are explicit.
- [x] The L0/L1/fallback execution model is explicit.
- [x] The TDD contract and anti-patterns are explicit.
- [x] The `built`/`review` terminal state and the no-`done` rule are explicit.
- [x] The wizard trigger and artifact rules are explicit.
- [x] Deferred work and failure/stop rules are explicit.
- [x] The engineer menu, Feature route, docs, and tests migration are listed.
- [x] All skill text will be English.

## Implementation evidence

- Commits: `7e650e6` (osp-implement-spec / osp-tdd / osp-wizard), `a8cee5a` (osp-build + engineer menus/routes/docs/test).
- Tests: `uv run pytest -q` -> 143 passed.
- Skills: the three new skills are English and have no Handoff section; `osp-build` now stops at `built`/`review`.
- Wiring: engineer menu, help table, Feature routes, README reading guide, and the routing test are updated.
- No new durable document; `osp-wizard` writes to `scripts/` only when committed.

## Out of scope

- Writing a specific feature's code.
- Changing the Orca dispatch/merge implementation.
- A new `osp-build-auto` or a standalone loop runner.
- The review/merge/accept stage design (separate Spec).
- The Phase 5/6 workflow details owned by other sessions.
