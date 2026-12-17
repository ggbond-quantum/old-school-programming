---
id: spec-2026-12-17-slice-terminology
type: spec
work_item: null
status: draft
supersedes: null
owner: pm
created: 2026-12-17
---

# Spec: Slice terminology rename (item Spec / slice Spec / slice_of)

- Date: 2026-12-17
- Status: draft
- traces_to: [ADR 2026-12-17 slice terminology](../adr/2026-12-17-slice-terminology.md) (accepted 2026-12-17)
- Tech refs: mechanism unchanged per [ADR 2026-12-16 unified slice dispatch](../adr/2026-12-16-unified-slice-dispatch.md); test edits follow [ADR 2026-12-17 retire prose-pinning tests](../adr/2026-12-17-retire-prose-pinning-tests.md)

## Background

"parent Spec / child Spec" wording implies a work-item hierarchy that the
2026-12-16 ADRs abolished: a child Spec is a vertical slice of one item K<n>.
Rename prose and skeleton keys to item Spec / slice Spec / `slice_of:` /
`item_branch` across live files; real parent/child work items (Experiment
children, Bug diagnostic children, kanban `parent` column, `osp_board.py`)
stay untouched. One commit per module; structural test tokens update in the
same commit as the prose they check; no new prose pins.

## Acceptance criteria

- [ ] M0 gate: the ADR is accepted (client decision recorded) before any edit.
- [ ] M1 osp-tickets + template: `skills/osp-tickets/SKILL.md` and
      `templates/spec/spec.md` use slice Spec, `slice_of:`, `item_branch`,
      `## Slice index`; template comment reads "Optional slice keys";
      structural checks in `tests/test_osp_tickets.py` updated (headings,
      field tokens), prose pins not replaced.
- [ ] M2 routes: `feature-agile.md`, `bug-agile.md` gain `## Slice delivery`;
      `mvp-greenfield.md` uses foundation slice / slices and `## Slice index`;
      `feature-refactor.md`, `bug-refactor.md`, `osp-mvp/SKILL.md` drop
      parent/child Spec wording; `tests/test_osp_mvp_route.py` "Parent and
      child Specs" token retired or updated per the prose-pin policy.
- [ ] M3 execution/delivery: `delivery-git.md`, `osp-dispatch/SKILL.md` +
      `references/execution.md`, `osp-build/SKILL.md` +
      `references/implement-spec.md`, `osp-propagate/SKILL.md` use slice Spec
      and item-branch mode.
- [ ] M4 T-large context: `osp-refactor/SKILL.md` + `references/tlarge-lane.md`,
      `osp-trd`, `osp-doc-review`, `osp-integrated-acceptance/SKILL.md` +
      `references/baseline.md`, `osp-bug-framing`, `osp-triage` say item Spec
      (or "the Spec"), never parent Spec.
- [ ] M5 docs writeback: `docs/README.md`, SAD 01/05/06/09/12 (glossary Slice
      entry notes the former names), `roles/pm/SOUL.md`,
      `skills/osp-workflow/doc-system.md`; docs index rebuilt.
- [ ] M6 key migration: the four K74 draft skeletons (2026-12-07
      host-manifest-matrix, installer-native-scopes, legacy-migration-verification,
      osp-root-path-contract) carry `slice_of: K74` and `item_branch` where
      `parent_branch` existed.
- [ ] Negative guard: no "child Spec", "Child delivery", "Child index", or
      "parent-branch" remains under `skills/` and `templates/`; Experiment
      `protocol_source`, kanban `parent` column, and `scripts/osp_board.py`
      are byte-identical.
- [ ] `python -m pytest tests/` green after every module commit.

## Write-back check

After all criteria pass, close the loop before declaring done:

- [ ] New architectural decision made? → ADR already written; mark accepted on client decision
- [ ] Architecture changed? → update SAD 12 glossary and 09 decision log (M5)
- [ ] Non-trivial technical requirements? → none beyond the ADR
- [ ] Project structure changed? → refresh the digest: `python scripts/osp_init.py`
