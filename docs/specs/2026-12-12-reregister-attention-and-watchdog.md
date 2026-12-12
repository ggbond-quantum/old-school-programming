---
id: spec-2026-12-12-reregister-attention-and-watchdog
type: spec
work_item: K107
status: satisfied
supersedes: null
owner: am
created: 2026-12-12
---

# Feature Spec: Re-register the attention and watchdog skills

- Date: 2026-12-12
- Status: satisfied
- Related ADR: [ADR 2026-12-12](../adr/2026-12-12-reregister-attention-and-watchdog.md).

## Goal

Make `osp-attention` and `osp-watchdog` first-class registered skills again,
with visible triggers and five-section entries, while keeping their complete
protocols in `references/`. `osp-worklog` and `osp-extension` stay internal
contracts.

## Acceptance criteria

- [x] `skills/osp-attention/SKILL.md` and `skills/osp-watchdog/SKILL.md` have a
      `[Process & team]` description, the five sections, and a `full` mode that
      points at `references/osp-attention.md` / `references/osp-watchdog.md`.
- [x] The two references contain the complete protocol bodies with no YAML
      frontmatter; the copies under `skills/osp-workflow/` are gone.
- [x] `skills/osp-workflow/README.md` lists only `worklog` and `extension` as
      internal contracts and points attention/watchdog readers at the skills.
- [x] `roles/am/role.toml` and `roles/am/SKILL.md` load the new skill paths.
- [x] The skill-surface test expects 31 skills, includes both in
      `Process & team`, and keeps only `worklog` / `extension` as contracts.
- [x] `docs/CONTEXT.md`, SAD 05, and the decision log reflect the 31-skill
      surface and the narrowed internal-contract definition.
- [x] Full suite, docs index, and SAD check pass.

## Verification result (2026-12-12)

- `skills/osp-attention/SKILL.md` and `skills/osp-watchdog/SKILL.md` are
  five-section entries with `[Process & team]` descriptions.
- The complete bodies moved to `references/` (173 and 112 lines); the
  `skills/osp-workflow/osp-attention.md` and `osp-watchdog.md` copies are gone.
- `skills/osp-workflow/README.md`, `roles/am`, the glossary, SAD 05, the
  decision log, and the generated skill inventory now use the new paths and the
  31-skill count.
- Tests: 34 targeted surface/budget/super-agent/trigger tests; full suite
  `437 passed, 2 skipped`; docs index `OK (211 entries)`; SAD `OK (15 files,
  0.4.2)`.

## Out of scope

- Protocol wording changes, new ticket fields, or watchdog check changes.
- Re-registering `osp-worklog` or `osp-extension`.
- Changing the `osp-workflow` contract directory itself.

## Verification

- `tests/test_osp_skill_surface.py` and `tests/test_osp_skill_budget.py` pass.
- `tests/test_osp_super_agent_layer.py` and `tests/test_osp_trigger.py` read the
  new reference paths.
- Full suite, docs index, and SAD check pass.
