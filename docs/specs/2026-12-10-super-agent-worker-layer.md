---
id: spec-2026-12-10-super-agent-worker-layer
type: spec
work_item: K95
status: satisfied
supersedes: null
owner: pm
created: 2026-12-10
size: T-medium
traces_to: adr-2026-12-10-super-agent-worker-layer
---

# Spec: Super-Agent Worker Layer

> **Superseded in part (2026-12-12, K108):** `relay`/`direct` interaction modes are removed; OSP now uses the Orca adapter as the only multi-agent transport. This document is kept as historical context.

- Date: 2026-12-10
- Status: draft
- Decision: [ADR Super-Agent worker layer](../adr/2026-12-10-super-agent-worker-layer.md)
- Size history: `T-medium @ intake (doc-only contract change; no product code,
  schema, migration, or dependency)`

## Background

The AM currently plays router and specialist dispatcher at once, and every
bot session opens its own child branch. In Orca this creates excessive
bot-to-bot traffic and merge overhead. The client wants the Super-Agent shape:
the AM routes one work item to the PM, the PM leads the worker chain
(architect/algo-designer → engineer → reviewer), and architecture/algorithm
routes stay user-initiated with the architect/algo-designer. This Spec pins the
resulting role, handoff, worktree, commit, and worklog contracts. Intent:
`docs/intent/new_structure.md` (task 1 only).

## Changes

| File | Change |
|---|---|
| `skills/osp-workflow/protocol.md` | Replace the single "front role" contract with **router**, **worker lead**, and **decision lead**; add the one-branch/one-worktree rule, the requirement-first + post-review commit batch, layer handoffs, and the delivery/decision client-surface rule. |
| `skills/osp-workflow/SKILL.md` | Stage 0 loads the route lead; stages 1–13 name the router, worker lead, or decision lead; delivery and decision routes diverge at intake. |
| `skills/osp-dispatch/SKILL.md` | Direct handoff is AM→PM and PM→specialist; one worktree per item; no per-role session branch for delivery work. |
| `skills/osp-triage/SKILL.md`, `skills/osp-triage/triage.md` | The route lead runs triage: router/front in delivery, the decision lead in architecture/algorithm; re-grade owner follows the worker lead. |
| `skills/osp-attention/SKILL.md` | Delivery tickets are PM-presented; decision tickets are decision-lead-presented; router tickets (merge/blocked) stay with the router. |
| `skills/osp-merge/SKILL.md` | The router merges a completed delivery item after the PM's done signal; relay PM merges; decision items have no merge. |
| `roles/am/SKILL.md`, `roles/am/role.toml` | AM is the delivery router only: intake, branch/worktree, PM handoff, merge, close; no specialist routing or framing. |
| `roles/pm/SKILL.md`, `roles/pm/role.toml` | PM is the delivery worker lead in both modes and the relay router; single delivery-route client interface; owns the worker chain and the commit batch. |
| `roles/architect/SKILL.md`, `roles/algo-designer/SKILL.md` | User-initiated decision leads; inside delivery items they are PM-dispatched workers and do not contact the client directly. |
| `roles/engineer/SKILL.md`, `roles/reviewer/SKILL.md` | PM-dispatched workers; the engineer produces and reports evidence, the reviewer reviews the uncommitted worktree and reports a verdict; both append worklogs; the PM commits. |
| Delivery routes (`osp-feature`, `osp-bug`, `osp-refactor`, `osp-experiment`, `osp-mvp`) | Stage tables and checklists name router, worker lead, and specialist workers; the commit timing follows protocol. |
| Decision routes (`osp-architecture`, `osp-algorithm`) | Intake and close belong to the decision lead; the AM references are removed; roundtable proposals move to the decision lead. |
| Shared skills sweep (`osp-grill`, `osp-problem-definition`, `osp-pr`, `osp-party-mode`, `osp-worklog`, `osp-help`, `osp-status`) | Replace "AM as universal front" with the route-lead mapping; keep direct/relay presentation rules. |
| `docs/sad/05_building_block_view.md`, `docs/sad/06_runtime_view.md`, `docs/sad/09_architecture_decisions.md`, `docs/sad/12_glossary.md`, `docs/sad/index.md` | Record the two-layer topology, role matrix, one-worktree model, and the new commit flow; add the decision-log row and bump the SAD version. |
| `tests/` | Update role/handoff/commit assertions to the new contract and add the two-layer regression checks. |

## Acceptance criteria

- [x] `protocol.md` defines router, worker lead, and decision lead; the mode/type matrix maps `direct`/`relay` and delivery/decision routes without a universal AM front role.
- [x] The AM role contains only router duties (intake/triage, work item, branch/worktree, PM handoff, merge queue, close) and states that specialist routing, framing, and content decisions are not AM work.
- [x] The PM role is the worker lead for all delivery routes in both modes, the single delivery client surface, the specialist dispatcher, and the commit owner; in relay it also carries router duties.
- [x] The architect and algo-designer roles are user-initiated decision leads; in delivery items they are PM-dispatched workers with no direct client channel.
- [x] Delivery uses one work item = one branch = one worktree; per-role session child branches are removed for delivery roles; the placement self-check and `orca worktree create` receipt rule remain.
- [x] `direct` handoffs are AM→PM and PM→specialist only; a failed handoff blocks the item with no worker/L0/self-execution fallback; `relay` uses the PM→sub-agent L0 brief.
- [x] The commit contract is requirement artifact first, then after independent review PASS the PM commits architecture documents, implementation documents, code, and `.osp/` worklogs/board in that order; each request names the producing role and the PM approves and executes.
- [x] Delivery client interface is the PM; architecture/algorithm client interface is the decision lead; merge/blocked router tickets stay with the AM (PM in relay); K86/K87 are amended for delivery only.
- [x] Every role appends its worklog after its task; delivery worklogs reach git in the post-review `.osp/` commit batch.
- [x] All ten route files name router, worker lead, and specialist workers consistently; no route requires the AM to dispatch a specialist.
- [x] The SAD views and decision log record the topology; the docs index rebuilds and the SAD version check passes.
- [x] The full test suite passes.

## Test plan

- `Grep` the skills and roles for the old universal-front wording (`front role` as AM in delivery, `AM dispatches`, per-role session branch) and confirm every hit is intentional.
- Assert the role packages: AM router-only, PM worker lead, decision leads, engineer/reviewer reporting and commit rules.
- Assert protocol terms: `router`, `worker lead`, `decision lead`, `requirement commit`, `post-review commit batch`, one worktree.
- `uv run pytest -q`.
- `python scripts/osp_docs_index.py rebuild` and `check`.
- `python scripts/osp_sad_check.py`.

## Evidence

- `skills/osp-workflow/protocol.md` — Lead roles matrix, requirement-first +
  post-review batch, one branch/worktree, router/PM/decision handoff, client
  surface rules.
- `roles/am/SKILL.md` — router only; `roles/pm/SKILL.md` — delivery worker lead;
  `roles/architect|algo-designer/SKILL.md` — user-initiated decision leads;
  `roles/engineer|reviewer/SKILL.md` — PM-dispatched workers, no commits.
- All ten route files: delivery routes use router/worker lead/specialist owners
  and no `AM checklist`; decision routes name the user-initiated decision lead.
- `tests/test_osp_super_agent_layer.py` asserts the contract; the existing role,
  dispatch, route, and brief tests were updated to the new wording.
- Independent reviewer verdict: PASS after fixing one Blocker (per-ticket
  worktree/merge remnants in `osp-implement-spec`/`osp-build`), one High
  (design-stage commit gates), and three Medium/Low contradictions.
- Full suite: `uv run pytest -q` -> 385 passed, 2 skipped.
- Docs index: 197 entries, OK. `osp_sad_check.py`: 15 files, version 0.3.9, OK.
- Dogfooding: this item itself used the new flow: requirement Spec commit
  first, independent review of the worktree, then the post-review batch.

## Out of scope

- Tasks 2–5 of `docs/intent/new_structure.md`: user/agent-invoked skill split, Serena skill规范, `.mode.json` single-agent compatibility, and the extensibility interface.
- New scripts or Orca API changes; the commit/merge gate scripts are reused unchanged.
- Parallel worktree management for delivery items.
