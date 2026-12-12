---
id: spec-2026-12-09-pm-front-relay
type: spec
work_item: K93
status: satisfied
supersedes: spec-2026-12-08-direct-client-qa (relay presenter only)
owner: pm
created: 2026-12-09
size: T-medium
traces_to: adr-2026-12-09-pm-front-relay
---

# Spec: PM Foreground in Relay

> **Superseded in part (2026-12-12, K108):** `relay`/`direct` interaction modes are removed; OSP now uses the Orca adapter as the only multi-agent transport. This document is kept as historical context.

- Date: 2026-12-09
- Status: draft
- Decision: [ADR PM foreground](../adr/2026-12-09-pm-front-relay.md)
- Size history: `T-medium @ product-definition (doc-only contract change; no
  product code, schema, migration, or dependency)`

## Background

In a single-agent host, the main agent is the only one that can show the host
Q&A card and spawn sub-agents. The current `relay` contract still loads the AM
as the account entry and presenter, so the client talks to the AM even though
the product manager is the natural foreground. The client wants PM to be the
single-agent front, with architect, engineer, and reviewer called as PM
sub-agents. The AM stays the front for multi-agent `direct` mode.

Worktrees are L1/Orca-only today; L0 serializes one brief at a time. The
work-item branch is created by the AM. With PM as the relay front, the branch
and process duties need an owner.

## Changes

| File | Change |
|---|---|
| `skills/osp-workflow/SKILL.md` | Stage 0 loads the **front role** (PM in `relay`, AM in `direct`); stages 1, 7, 9–12 name the front role for triage, dispatch, first pass, merge, accept, and close. |
| `skills/osp-workflow/protocol.md` | Add a **Front role** definition and mode mapping. Update client interaction modes: relay presents from the front role; PM's own round is `proxy: false`, a non-front role's round is `presented_by: pm`, `proxy: true`. Generalize the branch, commit-approval, and merge-execution duties to the front role. Add the worktree policy: no worktree by default in relay; PM creates the branch; parallel worktrees only under the recorded `Worktree root`, created/merged/cleaned by PM. |
| `skills/osp-triage/SKILL.md` | The front role runs triage; relay records in the PM worklog, direct in the AM worklog. Keep the step-0 `Project dir` / `Worktree root` gate. |
| `skills/osp-attention/SKILL.md` | The front role schedules, presents, and digests; relay presenter is PM; proxy semantics per ticket. |
| `skills/osp-dispatch/SKILL.md` | Mark direct/L1 only. Relay uses `osp_brief.py` and an L0 sub-agent; no worktree by default. |
| `skills/osp-merge/SKILL.md` | The front role does the branch first pass, writes the merge ticket, and merges after client approval. |
| `skills/osp-watchdog/SKILL.md` | The watchdog duty belongs to the front role (PM in relay, AM in direct). |
| `roles/pm/SKILL.md`, `roles/pm/role.toml` | PM states the relay front role and the process duties; in relay it presents its own round and relays sub-agent rounds verbatim. |
| `roles/am/SKILL.md` | AM is the direct-mode front; its package notes that PM carries the process duties in relay. |
| `skills/osp-feature/routes/feature-agile.md`, `feature-architecture.md` | The AM checklists become front-role checklists; notes are mode-aware. |
| Shared-skill sweep | Grep the shared skills (`osp-help`, `osp-status`, `osp-board`, `osp-sprint-planning`, `osp-retrospective`, type routes) for "the AM" as the required front; generalize where the duty is process, keep AM-specific text only for direct mode. |
| `docs/adr/2026-12-08-direct-client-qa.md`, `docs/specs/2026-12-08-direct-client-qa.md` | Amendment: in relay the presenter is the front role (PM), not the AM. |
| `docs/sad/06_runtime_view.md`, `docs/sad/12_glossary.md`, `docs/sad/index.md` | Record the front-role topology and the worktree policy; add a history row. |

## Acceptance criteria

- [x] `protocol.md` defines the front role (PM in `relay`, AM in `direct`) and the worktree policy; `osp-workflow` stage 0 loads it.
- [x] PM's role states the relay process duties (triage, board/plan/state, attention, branch, L0 brief, first pass, merge, close) and the presentation rule.
- [x] AM's role is the direct-mode front and notes the relay handover to PM.
- [x] Triage, attention, merge, and watchdog say "front role"; no shared skill requires the AM in relay.
- [x] Relay defaults to no worktree; PM creates the work branch; parallel worktrees use the recorded `Worktree root` and PM manages them.
- [x] Relay presentation: PM's own round `proxy: false`; a sub-agent round `presented_by: pm`, `proxy: true`; direct keeps the owning role as presenter.
- [x] Commit first pass and merge execution are front-role duties; script gates, the independent reviewer, and client acceptance are unchanged.
- [x] Both Feature routes' checklists are front-role and mode-aware.
- [x] The K86/K87 ADR/Spec amendments and the SAD record the change; docs index rebuilt.
- [x] The full suite passes.

## Test plan

- `Grep` the shared skills and routes for "the AM" as the required front; every remaining hit is direct-mode specific.
- `Grep` for `front role`, `presented_by: pm`, and `Worktree root`.
- `uv run pytest -q`.
- `python scripts/osp_docs_index.py rebuild` and `check`.
- `python scripts/osp_sad_check.py`.

## Evidence

- Grep sweep: the shared skills, the workflow core, and both Feature routes
  use "front role"; the remaining "AM" hits are direct-mode specific (the
  protocol's direct-mode bullet and the type-route tables, defined as the front
  role by `protocol.md` §Front role).
- Full suite: 370 passed, 2 skipped.
- Docs index: 193 entries, OK.
- `osp_sad_check.py`: 15 files, version 0.3.7, OK.

## Out of scope

- Orca API changes, new scripts, or automated L0 worktree management.
- Attention budgets, the size rubric, or a new role beyond PM/AM.
- The deferred T-large review details.
