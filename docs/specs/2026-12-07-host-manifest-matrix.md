---
id: spec-2026-12-07-host-manifest-matrix
type: spec
work_item: K76
status: draft
supersedes: null
owner: architect
created: 2026-12-07
size: T-medium
parent: K74
covers: parent Spec criteria 1, 2, 7; ADR 2026-12-07 §1, §2, §8
verify: manifest golden tests; version consistency; README matrix check
parent_branch: feat/K74-plugin-installation
---

# Spec: Host manifest matrix

- Date: 2026-12-07
- Status: draft
- traces_to: parent Spec `docs/specs/2026-12-07-plugin-installation.md`; ADR `docs/adr/2026-12-07-plugin-installation.md`
- Tech refs: `docs/trd/2026-12-07-plugin-installation/05_interfaces.md`; `scripts/osp_package.py`; existing `.trae-plugin/plugin.json`, `.claude-plugin/plugin.json`

## Background

The repository already ships Trae and Claude manifests. To install the bundle
from the repository, every supported host needs its own manifest or extension
file, the same bundle version, and one documented native command. Hosts that do
not support project-level install are documented user-only; no synthetic
project-level install is added.

## Acceptance criteria

- [x] Manifests exist for the agreed host set: Agent Plugins root, Claude plugin + self-hosted marketplace, Codex, Cursor, Copilot, Factory, Gemini extension, Qwen extension, Kimi, Hermes, OpenCode, and Trae/Trae CN local plugin; each points to `skills/` and carries the same version as `scripts/version.py`.
- [x] The README install matrix lists one native command per host, directly from this repository, without an official marketplace; every row is marked user, project, or user-only.
- [x] Golden tests parse every manifest and assert name, version, and skill path; a version mismatch fails.
- [x] No `scripts/` or `templates/` file moves; the bundle root layout is unchanged.

## Dependencies

None for manifest generation; ordered after K75 for commit sequence.

## Write-back

- [x] README install matrix is the durable user-facing documentation
- [x] SAD 07 deployment view delta proposed for the manifest families

## Evidence

- `tests/test_host_manifests.py`: 6 passed — shared name/version, Agent Plugins schema, marketplaces, Hermes YAML, README matrix, OpenCode doc.
- Full suite: 309 passed, 2 skipped.
- Manifests: root `plugin.json`; Claude plugin + self-hosted marketplace; Codex repo marketplace + plugin; Cursor, Kimi, Factory, Trae plugin manifests; Gemini/Qwen extensions; Hermes YAML; OpenCode install doc.
- README install matrix marks user, project, and user-only hosts; no official marketplace is required.
- SAD 07 delta is proposed in TRD 02 and applied at the K78 write-back.
