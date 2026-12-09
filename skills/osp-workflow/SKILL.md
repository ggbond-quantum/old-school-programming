---
name: osp-workflow
description: 'Internal core for the seven OSP type workflows. It carries the shared stages and gates; the user-facing entries are osp-feature, osp-bug, osp-refactor, osp-experiment, osp-architecture, osp-algorithm, and osp-mvp. Do not invoke this skill directly.'
---

# OSP Workflow Core

## Overview

This is the shared core, not a user-facing entry. The seven type workflows own
their triggers, primary documents, and type-specific stage tables; this core
owns the stages and gates they all use.

The **front role** is the client's account entry and process owner for the
session: `am` in `direct` (multi-agent), `pm` in `relay` (single agent).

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

0. **Load the front role** — read the role package in this order: `SOUL.md`,
   `role.toml`, `SKILL.md`. In `direct` mode the front role is `am`; in `relay`
   it is `pm`. The front role is the client's account entry and process owner
   for the session.
0a. **Watchdog** — the front role runs `/osp-watchdog` before dispatch and at
    each checkpoint.
0b. **Triggers** — drain `route=am|ticket` from `.osp/triggers.jsonl` with
    `osp_trigger.py list`; route each to a work item or a ticket before new
    work. In relay the front role drains `route=am` too.
1. **Intake** — the front role runs `/osp-triage`: type, family, size,
   decision class, attention budget, links, capabilities; create `K<n>` and move
   it to `doing`.
2. **Framing** — route to the specialist named by the type workflow. The client
   confirms the problem, boundaries, and acceptance at the framing gate. Never
   skip it; record the confirmed framing in the primary document.
3. **Specify** — the specialist writes the primary document:
   - Spec for feature / bug / experiment;
   - Refactor Spec for refactor;
   - ADR + TRD for architecture;
   - Algorithm Note for algorithm;
   - parent Spec plus the living PRD, living SAD, change TRD, and ADR(s) for
     mvp.
   Specs use checkable `- [ ]` criteria; an ADR or Algorithm Note needs an
   accepted status and a recorded decision.
4. **Session checklist and board** — the front role refreshes `.osp/plan.md`
   with Task / Spec / Board / Stage / Type / Owner / Attention budget, and
   mirrors the Spec criteria. Keep the board row `doing`; update
   `.osp/state.md`.
5. **Role cast** — the front role reads `roles/<id>/SOUL.md`, `role.toml`, and
   `SKILL.md` (in that order) for the 1–4 roles the workflow is considering.
   Do not load a role you have not read. In `relay`, PM calls those roles as
   sub-agents; in `direct`, the AM hands work to them. During implementation,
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
   fallback. Serena is optional (fallback: file reads + grep).
7. **Dispatch** — `relay` (L0): the front role PM builds one self-contained
   brief with `scripts/osp_brief.py` and calls a sub-agent; no worktree by
   default, sub-agents run serially in the work-item working tree. `direct`
   (L1): run `/osp-dispatch` with `scripts/osp_brief.py` and Orca workers. Orca
   worktrees stay on the project's drive: pin the project `worktree-base-path`
   and verify the receipt path; never accept the default
   `%USERPROFILE%\orca\workspaces` root when the repository lives elsewhere.
   Each bot session gets one child branch created with `orca worktree create`;
   never reuse a branch. In `direct` mode a direct-mode handoff goes to the
   role's bot with `orca orchestration send --to bot:<name> --type handoff`;
   the AM must never start a worker as a substitute, and a failed handoff stops
   the item. Prefer worklog entries over documents when assembling context: select records via
   `.osp/context/manifests/<id>.json` (parallel `worklog` selectors), and use
   `--context` excerpts only for what the log cannot answer. For an L1 worker
   dispatch, record it with `scripts/osp_events.py worker-start`.
8. **Execute** — the engineer runs TDD (RED → GREEN) using `osp-build` /
   `osp-implement-spec` / `osp-tdd`; a refactor uses the behavior baseline
   instead of RED/GREEN. The commit gate:
   `.osp/commit-request.json` with role / item / session / message / files /
   evidence; the front role approves it, stages exactly the listed files, and
   commits.
9. **Review** — the reviewer independently verifies the diff, the Spec criteria,
   and the evidence, then records the verdict in the worklog. The front role
   does the first pass on scope, files, evidence, and conflicts.
10. **Merge** — for delivery workflows, run `/osp-merge`:
    `scripts/osp_merge_gate.py check`, then the mandatory merge ticket; the
    client approves; the front role merges locally with `--no-ff`. Local
    branches only; no PR-hosted merge, never auto-merge. A decision workflow
    (Architecture or Algorithm) skips merge; its client decision is the
    acceptance.
11. **Accept** — the reviewer evidence gate plus the client acceptance gate, per
    the type matrix. A decision workflow accepts at its decision gate; it has no
    separate acceptance gate. The front role signs neither gate, except the
    Feature route's reversible small changes when review is skipped; one-way
    doors and T-large never skip review.
12. **Writeback and close** — the front role updates the primary document,
    appends the docs index event, appends the worklog, refreshes the digest if
    the structure changed, checks off every criterion, then moves the board row
    to `done` only when the applicable gates pass.
13. **Report** — the work item, commit hashes, worklog paths, attention touches
    used versus budget, and remaining risks.
14. **Never argue with the evidence gate** — if the Stop hook bounces the
    wrap-up, finish the unchecked criteria or mark stale ones updated; never
    bypass.

## Shared contracts

- `protocol.md` — commit requests, worklog timing, review matrix, merge/accept,
  stage handoff.
- `osp-triage` — type/family/size, the type -> workflow table, and the
  five-signal rubrics.
- Role packages live in `roles/<id>/`. The front role (AM in `direct`, PM in
  `relay`) schedules and records; specialists own content; the client owns
  product, architecture, algorithm, merge, and acceptance.
- Attention tickets, slots, and checkpoints live in `/osp-attention`.

## Boundaries

- This core has no user trigger; it is invoked by one of the seven workflows.
- No type-specific stage table; the workflow owns it.
- No product, architecture, algorithm, or code decision.
- No Handoff section; external routing belongs to the role preflight and
  `.osp/capabilities.md`.
