---
id: spec-2026-12-07-merge-osp-architect
type: spec
work_item: K79
status: accepted
supersedes: null
owner: am
created: 2026-12-07
---

# Spec: Merge osp-architect into architect

- Date: 2026-12-07
- Status: accepted
- Traces to: [SAD 05 building block view](../sad/05_building_block_view.md) (role
  package contract); [SAD data-and-state view](../sad/views/data-and-state.md)
- Tech refs: `roles/architect/`; `roles/osp-architect/`; `.osp/roles.db`;
  `scripts/osp_events.py`

## Background

The role roster carries two architect roles. `osp-architect` is retired
(`status = "inactive"`, 0 worklog records, no business data rows) but still
holds an active row in `roles.db` and ~30 live references across skills,
docs, and tests. `architect` (Winston) is the living role: 17 worklog records,
7 worklog + 7 commit-request rows, current SKILL and SOUL.

## Goals and non-goals

**Goals**

- One architect role: `architect` survives, `osp-architect` disappears.
- Absorb the one unique asset (the ADR-drafting menu entry; the reversibility
  principle line into the SOUL).
- Live references cleaned; history untouched.

**Non-goals**

- No role-id rename machinery changes (`osp role-rename` stays as is).
- No new roles in this item (ui-designer is the follow-up item).
- Worklog history strings are never edited.

## Decisions

| # | Decision |
|---|---|
| D1 | Survivor is `architect`; `roles/osp-architect/` is deleted entirely (F1-A). |
| D2 | Content absorption: the ADR menu entry (prompt-type, "Freeze a real architectural decision with alternatives considered") is added to `roles/architect/role.toml`; the principle "Freeze decisions only when they are reversible at a stated cost." joins the SOUL principles. The DOC menu entry and the stale `docs/trd/<date>-<title>/` SKILL are dropped — architect's CA/CD skills already cover them. |
| D3 | Data migration: in one transaction delete the `osp-architect` row from `roles.db` and insert a `role_events` audit record documenting the merge (source id, survivor id, timestamp, zero-record note). Git history is the backup; no tombstone row remains. |
| D4 | Reference boundary: skills, docs (SAD, README, capabilities), and tests are updated so live text no longer names `osp-architect`, except recorded history (worklog records) and one-line "merged into architect in K79" notes where a sentence needs the fact. |
| D5 | Tests that assert osp-architect routing/existence are updated to assert the merged behavior; the full suite must pass. |

## Acceptance criteria

- [x] AC1 `roles/osp-architect/` does not exist; `roles/architect/role.toml` carries the absorbed ADR menu entry; `roles/architect/SOUL.md` carries the reversibility principle. (menu codes CA/CD/DM/PT/ADR/IR unique; tomllib parse OK)
- [x] AC2 `roles.db` has no `osp-architect` row; the audit trail records the merge (one `role_events` insert naming source, survivor, and timestamp), performed in a single transaction. (`merge / osp-architect / architect / 2026-12-07T04:21:58+00:00 / run_id=K79`)
- [x] AC3 Live-reference cleanup done: `grep -r osp-architect` over `skills/`, `docs/`, `tests/`, `scripts/` returns only history records and explicit "merged into architect (K79)" notes. (skills/scripts zero; SAD + routing-test merge notes only)
- [x] AC4 Full pytest suite passes, including the updated routing/lanes tests. (324 passed, 2 skipped, 60.08s)
- [x] AC5 SAD 05/data-and-state and `docs/README.md` match the single-architect roster. (05:122-126, data-and-state:277-278, README:142)
