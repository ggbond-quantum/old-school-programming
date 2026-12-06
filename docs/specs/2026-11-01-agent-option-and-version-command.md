# Spec: Agent option and version command

- Date: 2026-11-01
- Status: satisfied
- Size: T-medium
- Board: K23
- Tech refs: TRD docs/trd/archive/2026-10-27-role-management-system/conventions.md

## Background

The installed CLI already provides `osp install <project> --agent trae`, defaults to Trae, and rejects unsupported agents. Preserve that contract while adding an offline version command and advancing every shipped version surface to 0.2.0. Future hosts will use their own native integration mechanisms; this task does not build a speculative adapter framework or replace Trae-native programming capabilities.

## Acceptance criteria

- [x] C1 Regression tests prove that omitted `--agent` and explicit `--agent trae` retain the current install behavior, while an unsupported agent exits 2 and reports `available: trae`.
- [x] C2 `osp version` exits 0 without contacting the role server, writes exactly `OSP 0.2.0` to stdout, and is listed by `osp help`; no `osp --version` alias is introduced.
- [x] C3 `pyproject.toml`, the server, the shipped version constant, installer/runtime metadata, and built Trae plugin manifests and install paths consistently resolve to 0.2.0.
- [x] C4 Focused CLI/version/package/install tests and the full test suite pass; `python scripts/build_installer.py` rebuilds `build/osp-setup.exe`, and an isolated installed runtime executes `osp version` successfully.

## Write-back check

- [x] No ADR required: the change preserves the existing `--agent` / `install.json.agent` seam and adds no new architecture.
- [x] Update existing TRD/installer and user-facing CLI documentation for `osp version`, 0.2.0, and the Trae-only boundary.
- [x] Project structure is unchanged; no `osp_init` or digest refresh is required.
