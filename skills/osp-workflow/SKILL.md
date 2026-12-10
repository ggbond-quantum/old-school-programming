---
name: osp-workflow
description: 'Internal core for the seven OSP type workflows. It carries the shared stages and gates; the user-facing entries are osp-feature, osp-bug, osp-refactor, osp-experiment, osp-architecture, osp-algorithm, and osp-mvp. Do not invoke this skill directly.'
---

# OSP Workflow Core

## Overview

This is the shared core, not a user-facing entry. The seven type workflows own
their triggers, primary documents, and type-specific stage tables; this core
owns the stages and gates they all use.

OSP has three lead roles. The **router** (`am` in `direct` delivery) owns
intake, the work item, the one branch/worktree, the PM handoff, the merge
queue, and close. The **worker lead** (`pm` for every delivery route; also the
router in `relay`) owns the item's content: the delivery client interface,
requirement documents, specialist dispatch, the review loop, and the commit
batch. The **decision lead** (`architect` for architecture, `algo-designer`
for algorithm) is user-initiated and owns its route from intake to close.

## Seven workflows

| Type | Workflow |
|---|---|
| feature | `osp-feature` |
| bug | `osp-bug` |
| refactor | `osp-refactor` |
| experiment | `osp-experiment` |
| architecture | `osp-architecture` |
| algorithm | `osp-algorithm` |
| mvp | `osp-mvp` |

Every workflow starts with `/osp-triage`; the type -> workflow table and the
five-signal size rubrics live in `osp-triage`.

## Shared stages

0. **Load the route lead** — read the role package in this order: `SOUL.md`,
   `role.toml`, `SKILL.md`. Delivery in `direct`: the router (`am`) runs intake
   and hands to the worker lead (`pm`). Delivery in `relay`: the PM is both.
   A decision route loads the decision lead (`architect` / `algo-designer`).
0a. **Watchdog** — the route lead runs `/osp-watchdog` before dispatch and at
    each checkpoint.
0b. **Triggers** — drain `route=am|ticket` from `.osp/triggers.jsonl` with
    `osp_trigger.py list`; route each to a work item or a ticket before new
    work. In relay the PM drains them too.
0c. **Extensions** — read the `Extensions:` line in `.osp/plan.md`. When it
    names ids, run `python scripts/osp_extension.py check` and load
    `skills/osp-extension/SKILL.md`; at each matching stage apply the enabled
    checks, document requirements, and the attached skill. An invalid enabled
    registry is `BLOCKED: invalid extensions`; `none` changes nothing.
1. **Intake** — the router (decision lead for a decision route) runs
   `/osp-triage`: type, family, size, decision class, attention budget, links,
   capabilities; create `K<n>` and move it to `doing`. A delivery item is
   handed to the worker lead; the router keeps the board/state.
2. **Framing** — the worker lead (delivery) or the decision lead (decision)
   runs the framing conversation. The client confirms the problem, boundaries,
   and acceptance at the framing gate; the gate needs at least one recorded
   grill round (or an inherited parent framing `D<n>`) and a closed
   eight-category census. Never skip it; a Spec without that evidence is
   blocked. Delivery specialists do not open a client channel; their questions
   go through the PM.
3. **Specify** — the worker lead writes the requirement artifact: PRD for
   T-large, Plan + Spec otherwise (Spec alone for T-small), using checkable
   `- [ ]` criteria. A decision lead writes its ADR or Algorithm Note with an
   accepted status and a recorded decision. This is the requirement commit in
   a delivery item.
4. **Session checklist and board** — the worker lead refreshes `.osp/plan.md`
   with Task / Spec / Board / Stage / Type / Owner / Attention budget /
   Extensions and mirrors the Spec criteria; the router keeps the board row
   `doing` and `.osp/state.md`. In relay the PM does both.
5. **Role cast** — the worker lead reads `roles/<id>/SOUL.md`, `role.toml`, and
   `SKILL.md` (in that order) for the 1–4 specialist workers the route is
   considering. Do not load a role you have not read. During implementation,
   wake `ui-designer` when the request touches user interfaces, 3D modeling, or
   game assets.
6. **Capability routing** — read `.osp/capabilities.md`. It lists each agent's
   installed skills, plugins, and MCP servers by name/description. The full
   inventory is a large JSON; do not read it whole. Query it with
   `python scripts/osp_capabilities.py --find <text> [--agent <id>] [--kind
   skills|plugins|mcps]`. Match the task by name/description, preferring an MCP,
   then a functionally non-overlapping plugin or skill, then the OSP fallback.
   Record `capability`, `tool`, `fallback`, and `required|optional` in
   `.osp/plan.md`. A missing required capability is `BLOCKED: missing
   <capability>`; a missing optional one records `none` and uses the OSP
   fallback. Serena is optional (fallback: file reads + grep); when the MCP is
   present, load `skills/serena/SKILL.md` and query symbols before reading
   whole files.
7. **Dispatch** — `direct` delivery has exactly two direct-mode handoff links:
   the router hands the item to the PM bot, and the PM hands stages to
   specialist bots; never the router to a specialist. `relay` (L0): the PM builds one
   self-contained brief with `scripts/osp_brief.py` and calls a sub-agent.
   Delivery uses one work item = one branch = one worktree; every delivery
   worker runs in that worktree, serially, with no per-role session branch.
   Placement follows the `orca worktree create` receipt and every receiving
   role runs the placement self-check. A failed handoff stops the item
   (`blocked`); the sender must never start a worker, and there is no worker,
   L0, or self-execution fallback. Record a
   dispatch in the worklog and board note; prefer worklog entries over
   documents when assembling context (`.osp/context/manifests/<id>.json`).
8. **Execute** — the worker lead runs the chain: design specialist ->
   `engineer` (TDD, RED -> GREEN) -> independent `reviewer`. A refactor uses
   the behavior baseline instead of RED/GREEN. Workers produce files and
   evidence; they do not commit. The commit gate stays in
   `.osp/commit-request.json`.
9. **Review** — the reviewer independently verifies the worktree against the
   requirement commit, the Spec criteria, and the evidence, then records the
   verdict in the worklog. A delivery review happens before the commit batch,
   so it sees untracked files and working-tree changes. The worker lead does no
   self-review.
10. **Commit batch** — the requirement artifact was committed first. After a
    passing review, the worker lead commits in order: architecture documents,
    implementation documents, code, then `.osp/` worklogs/board. Each commit
    request names the producing role; the worker lead approves and executes.
    A failed review returns to the worker chain; a scope change returns to
    framing and a new requirement commit.
11. **Merge** — the worker lead signals done (branch head, commit list, review
    verdict) to the router. The router runs `/osp-merge`:
    `scripts/osp_merge_gate.py check`, then the mandatory merge ticket; the
    client approves; the router merges locally with `--no-ff`. In `relay` the
    PM does it. Local branches only; no PR-hosted merge, never auto-merge. A
    decision workflow skips merge; its client decision is the acceptance.
12. **Accept** — the reviewer evidence gate plus the client acceptance gate, per
    the type matrix. A decision workflow accepts at its decision gate; it has no
    separate acceptance gate. The route lead signs neither gate, except the
    Feature route's reversible small changes when review is skipped; one-way
    doors and T-large never skip review.
13. **Writeback and close** — the worker lead updates the primary document and
    the docs index event, appends the worklog, refreshes the digest if the
    structure changed, checks off every criterion. The router moves the board
    row to `done` only when the applicable gates pass; in `relay` the PM does
    it; a decision lead closes its own item.
14. **Report** — the work item, commit hashes, worklog paths, attention touches
    used versus budget, and remaining risks.
15. **Never argue with the evidence gate** — if the Stop hook bounces the
    wrap-up, finish the unchecked criteria or mark stale ones updated; never
    bypass.

## Shared contracts

- `protocol.md` — the three lead roles, commit requests and the delivery
  requirement/batch flow, worklog timing, review matrix, merge/accept, stage
  handoff.
- `osp-triage` — type/family/size, the type -> workflow table, and the
  five-signal rubrics.
- Role packages live in `roles/<id>/`. The router schedules and records; the
  worker lead owns the delivery item; the decision lead owns a decision item;
  specialists own content; the client owns product, architecture, algorithm,
  merge, and acceptance.
- Attention tickets, slots, and checkpoints live in `/osp-attention`.

## Boundaries

- This core has no user trigger; it is invoked by one of the seven workflows.
- No type-specific stage table; the workflow owns it.
- No product, architecture, algorithm, or code decision.
- No Handoff section; external routing belongs to the role preflight and
  `.osp/capabilities.md`.
