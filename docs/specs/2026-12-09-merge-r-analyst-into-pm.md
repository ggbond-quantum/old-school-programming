---
id: spec-2026-12-09-merge-r-analyst-into-pm
type: spec
work_item: K92
status: accepted
supersedes: null
owner: am
created: 2026-12-09
---

# Spec: Merge the r-analyst role into pm and delete r-analyst

> **Superseded in part (2026-12-12, K108):** `relay`/`direct` interaction modes are removed; OSP now uses the Orca adapter as the only multi-agent transport. This document is kept as historical context.

- Date: 2026-12-09
- Status: accepted
- Traces to: [SAD 05 building block view](../sad/05_building_block_view.md);
  [K79 merge precedent](2026-12-07-merge-osp-architect.md)
- Tech refs: `roles/pm/`, `roles/r-analyst/`, `skills/osp-problem-definition/`,
  `tests/test_osp_routing.py`

## Background

The roster splits "turn a vague request into confirmed, checkable
requirements" (r-analyst, Ivar) from "organize vision into PRD, epics,
stories" (pm, John). The client wants one owner: pm absorbs everything,
r-analyst is deleted. r-analyst is an active framing-gate specialist with ~40
live references across 10 skills, 5 test files, and 7 SAD views, so this is a
T-medium merge, not a K79-style tombstone removal.

## Goals and non-goals

**Goals**

- pm absorbs the r-analyst duties at the role level (menu item + procedure
  sections); the workflow stage orchestration is untouched.
- r-analyst package deleted; live references cleared; r-analyst worklog
  records migrated into pm's worklog.

**Non-goals**

- No change to osp-problem-definition stage orchestration (K87 direct mode and
  K88 doc-convergence decisions stand); only the executing specialist changes.
- No change to size grading ownership (stays with osp-triage).
- Historical specs/ADRs/worklogs keep their r-analyst mentions as history.

## Decisions

| # | Decision |
|---|---|
| D1 | pm (John) absorbs all r-analyst duties; `roles/r-analyst/` is deleted and every live reference is cleared. |
| D2 | pm package gains a `REQ` menu item (batched grill round + size grading + PRD or Plan+Spec) and absorbs Ivar's Reads / Produces / Checklist sections into SKILL.md. SOUL.md is unchanged. |
| D3 | Reference boundary: live surfaces change (`skills/` 10 files, 5 test files, SAD 01/03/05/06/08/data-and-state, docs/README, roles/am/SKILL.md, `.osp/context/architecture.md`, `docs/prd/user-flows.md`); historical specs/ADRs/worklogs/kanban rows stay verbatim. |
| D4 | r-analyst's worklog.jsonl entries are appended verbatim to `.osp/roles/pm/worklog.jsonl` (append-only migration, no rewriting). |
| D5 | Routing test role count 12→11 with a K92 comment. |

## Acceptance criteria

- [ ] AC1 `roles/r-analyst/` no longer exists; `roles/pm/role.toml` has the `REQ` menu item; `roles/pm/SKILL.md` carries Reads / Produces / Checklist absorbed from Ivar; package parses (tomllib).
- [ ] AC2 Routing tests assert 11 roles and pass; full pytest suite passes.
- [ ] AC3 Live-reference sweep: grep for `r-analyst` across skills/, tests/, live docs, and roles/ returns only historical records (specs/ADRs/worklogs/kanban history) and the migration note.
- [ ] AC4 `.osp/roles/pm/worklog.jsonl` contains the six migrated r-analyst entries verbatim, and r-analyst's worklog file is gone.
- [ ] AC5 SAD views and docs/README are synced; osp_brief dry-run on the pm package still succeeds.
