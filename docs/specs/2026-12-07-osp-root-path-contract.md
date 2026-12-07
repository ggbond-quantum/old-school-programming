---
id: spec-2026-12-07-osp-root-path-contract
type: spec
work_item: K75
status: draft
supersedes: null
owner: architect
created: 2026-12-07
size: T-medium
parent: K74
covers: parent Spec criterion 3; ADR 2026-12-07 §4 + amendment; TRD 05/06
verify: foreign-cwd OSP_ROOT test; install.json validation test
parent_branch: feat/K74-plugin-installation
---

# Spec: OSP_ROOT path contract

- Date: 2026-12-07
- Status: draft
- traces_to: parent Spec `docs/specs/2026-12-07-plugin-installation.md`; ADR `docs/adr/2026-12-07-plugin-installation.md`
- Tech refs: `.osp/context/scans/K74-architecture-scan.md`; `docs/trd/2026-12-07-plugin-installation/05_interfaces.md`, `06_events.md`; `scripts/osp_hook.py`, `scripts/osp_init.py`, `skills/osp-init/SKILL.md`

## Background

Skills keep their existing `scripts/...` and `templates/...` references. After a
host installs the bundle, those references must resolve against the bundle
root, not the project root. The SessionStart hook already runs in every OSP
project; it is the one cross-host place that can define OSP_ROOT. `/osp-init`
must record and validate the same root, and the known gap where `osp_init.py`
ignores `.osp/install.json` must close.

## Acceptance criteria

- [x] `on_session_start` emits `OSP_ROOT=<absolute bundle root>` derived from the hook's own location, without assuming the project cwd; a test runs the hook from a foreign cwd and asserts the injection.
- [x] `osp_init.py` resolves its payload in this order: `.osp/install.json` `osp_root` → project-local `scripts/` → skill-relative `../../scripts/`; it validates existence and stops with a clear message when none exists.
- [x] No mass rewrite of skill files: a representative skill command resolves through OSP_ROOT, and `python <OSP_ROOT>/scripts/osp_attention.py status` succeeds from a foreign cwd in the test.
- [x] The path order and the missing-root case are covered by tests; the existing suite stays green.

## Dependencies

None. First child on `feat/K74-plugin-installation`.

## Write-back

- [x] ADR amendment already recorded; no new architecture decision
- [x] Update `skills/osp-init/SKILL.md` path prose if the resolver order changes

## Evidence

- `tests/test_osp_root_path.py`: 4 passed — foreign-cwd SessionStart injection, uninitialized injection, install.json recording, invalid-root preservation.
- Full suite: 303 passed, 2 skipped.
- `scripts/osp_hook.py` `bundle_root()` + SessionStart hint; `scripts/osp_init.py` `resolve_osp_root()` + install.json recording.
- `skills/osp-init/SKILL.md` path prose updated.
