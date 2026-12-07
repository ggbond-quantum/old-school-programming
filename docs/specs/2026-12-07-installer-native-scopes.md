---
id: spec-2026-12-07-installer-native-scopes
type: spec
work_item: K77
status: draft
supersedes: null
owner: engineer
created: 2026-12-07
size: T-medium
parent: K74
covers: parent Spec criteria 4, 5; ADR 2026-12-07 §3, §5, §7; TRD 03/04/05/06/07
verify: scope refusal test; duplicate-hook test; no-role-seeding test; foreign-cwd hook verification
parent_branch: feat/K74-plugin-installation
---

# Spec: Installer native scopes and hooks

- Date: 2026-12-07
- Status: draft
- traces_to: parent Spec `docs/specs/2026-12-07-plugin-installation.md`; ADR `docs/adr/2026-12-07-plugin-installation.md`
- Tech refs: `docs/trd/2026-12-07-plugin-installation/03_data-model.md`–`07_file-safety.md`; `scripts/osp_install.py`, `scripts/osp_hook.py`

## Background

`osp_install.py` currently writes only Trae hooks and still seeds roles. This
child makes it scope-aware, adds host selection, removes role seeding, ships
plugin-native hooks where available, writes hooks only for the remaining hosts,
and prevents duplicate OSP hooks.

## Acceptance criteria

- [x] `--scope user|project` honors native host scopes; a user-only host refuses `--scope project` with a clear message and exit code; `--scope user` works everywhere.
- [x] `--agents auto|all|<list>` selects hosts; `--user-hooks` is meaningful only with user scope; role seeding is removed or off by default.
- [x] Plugin-native hook manifests are shipped where supported; installer-written hooks are used only for the remaining hosts; the installer records every managed hook in `.osp/install.json` and skips a config that already carries an OSP hook.
- [x] A user-scope install without `.osp/config.json` has no hook side effects; project scope writes state and Git hooks; a bad commit is blocked in a fresh project.
- [x] Tests cover scope refusal, duplicate detection, no-role-seeding, and the foreign-cwd hook verification.

## Dependencies

K75 (OSP_ROOT injection) and K76 (host list and manifests).

## Write-back

- [x] SAD 06 runtime view hooks delta and SAD 05/07 install surface delta
- [x] `.osp/install.json` schema fields documented in the TRD

## Evidence

- `tests/test_install_scopes.py`: 10 passed — user scope inert, user hooks gated, user-only refusal, plugin-native skip, multi-host, duplicate detection, no role seeding, user-scope hook guard, plugin-native manifest.
- Full suite: 319 passed, 2 skipped.
- `scripts/osp_install.py`: `--scope`, `--agents`, `--user-hooks`, `--seed-roles`; host registry; `.osp/install.json` records `scope`, `agents`, `hooks`, `plugin_native`, `git_hooks`.
- `scripts/osp_hook.py`: user-scope hook is inert without `.osp/config.json`.
- `hooks/hooks.json`: Claude plugin-native hook manifest.
- README installer section and TRD 03/05 updated.
- SAD 05/06/07 deltas are proposed in the TRD and applied at K78.
