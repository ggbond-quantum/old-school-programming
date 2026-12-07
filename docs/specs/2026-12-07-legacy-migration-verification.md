---
id: spec-2026-12-07-legacy-migration-verification
type: spec
work_item: K78
status: draft
supersedes: null
owner: engineer
created: 2026-12-07
size: T-medium
parent: K74
covers: parent Spec criteria 6, 7, 8; ADR 2026-12-07 §6, §8; TRD 09/11
verify: legacy detection report; no-deletion test; README matrix; Trae CN/Claude smoke; docs index/SAD checks
parent_branch: feat/K74-plugin-installation
---

# Spec: Legacy migration and release verification

- Date: 2026-12-07
- Status: draft
- traces_to: parent Spec `docs/specs/2026-12-07-plugin-installation.md`; ADR `docs/adr/2026-12-07-plugin-installation.md`
- Tech refs: `docs/trd/2026-12-07-plugin-installation/09_observability.md`, `11_rollout-rollback.md`; `scripts/osp_install.py`, `README.md`

## Background

Existing Trae and Claude users may have plugin copies and old hook commands.
The new install model must detect them, report absolute paths, and never delete
without explicit confirmation. This child also closes the release evidence:
README matrix, Trae CN and Claude smoke tests, docs index, and SAD checks.

## Acceptance criteria

- [x] Legacy Trae/Claude plugin directories and old OSP hook commands are detected; the report lists absolute paths; no file is deleted without `--remove-legacy-plugin` and an explicit confirmation.
- [x] The README install matrix and migration notes are final; user-only hosts are stated; no official marketplace is required.
- [x] Trae CN and Claude Code smoke results are recorded; all other hosts are labelled config-level verification with their manifest test evidence.
- [x] `--uninstall` removes only OSP-managed entries and leaves roles, docs, board, and work logs intact.
- [x] Full pytest, docs index check, and `osp_sad_check.py` pass; SAD 05/06/07/09 and `views/data-and-state.md` are updated.

## Dependencies

K77 (installer scopes and hooks).

## Write-back

- [x] SAD 05/06/07/09 + views/data-and-state updates; decision log entry
- [x] Parent Spec integrated acceptance evidence table

## Evidence

- `tests/test_install_migration.py`: 5 passed — detection, confirmation refusal, confirmed removal, install integration.
- Full suite: 324 passed, 2 skipped.
- Trae CN smoke: installer writes the host hook config and `verify_hook` passes from a foreign cwd.
- Claude Code smoke: `hooks/hooks.json` is valid and the foreign-cwd OSP_ROOT injection test passes; host launch is not available in this environment.
- Other hosts: config-level manifest golden tests.
- README migration note added; SAD 05/06/07/09 and `views/data-and-state.md` updated.
- docs index 177 entries OK; `osp_sad_check.py` OK (0.3.1).
- The parent K74 integrated acceptance table is prepared at close.
