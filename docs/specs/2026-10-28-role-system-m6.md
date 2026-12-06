# Spec: Role system milestone M6 — Windows installer and `osp` CLI

- Date: 2026-10-28
- Status: satisfied
- traces_to: PRD docs/prd/archive/2026-10-27-role-management-system/ (F15)
- Tech refs: TRD docs/trd/archive/2026-10-27-role-management-system/

## Background

M5 made the runtime machine-level and wired projects from a repo checkout. Other people still need Python, Node, uv, and a cloned repo. M6 packages the machine runtime as a per-user Windows installer: choose a directory, get a uv environment built from a bundled Python and vendored packages, get `osp` (plus `node`/`python` fallbacks) on PATH, and install/uninstall cleanly. The installer is built into `build/`, which is never tracked.

## Acceptance criteria

- [x] C1 `python scripts/build_installer.py` produces `build/osp-setup.exe` (PyInstaller one-file) plus a staged payload; `build/` is gitignored; the build supports `--skip-download` and `--no-exe`.
- [x] C2 The installer runs per-user without admin, defaults to `%LOCALAPPDATA%\Programs\OSP`, and lets the user choose the install directory.
- [x] C3 The payload is fully offline: bundled Python, `uv.exe`, portable `node.exe`, vendored fastapi/uvicorn; the installer creates `.venv` with uv and copies the vendored packages — no network at install time.
- [x] C4 The installer writes `bin\osp.cmd`, `bin\python.cmd`, `bin\node.exe`, and appends `<install>\bin` to `HKCU\Environment\Path` exactly once; `osp status` works from any directory; `--no-path` skips the PATH edit.
- [x] C5 `osp` exposes `install <project>`, `serve`, `status`, `stop`, `projects`, and delegates `roles|board|board-add|board-move|run-start|run-close|request|requests|approve|reject|log` to the bundled roleloader; `osp install` wires a project (hooks merge + backup, roles seed, config, registry) and the machine server serves it.
- [x] C6 Uninstall removes the install tree, the PATH entry, and the HKCU uninstall key; it keeps `roles/`, `docs/`, `.osp/kanban.md`, and `.osp/roles/`.
- [x] C7 ADR, TRD (build/CLI/PATH), PRD F15, roadmap M6, and README are synced; pytest and node tests stay green; a live silent install → `osp` from another cwd → project wiring → uninstall smoke is recorded.

## Write-back check

- [x] New decision? → ADR 2026-10-28-windows-installer-and-osp-cli.
- [x] Architecture/conventions changed? → TRD build pipeline, installed layout, PATH rules, CLI contract.
- [x] Commands changed? → README install section + `commands/roleloader.md` note that `osp` wraps it.
- [x] Structure changed? → `python scripts/osp_init.py`; kanban row to `done`.

## Out of scope

- macOS/Linux installers, code signing, auto-update, MSI/WiX.
- Docker (later milestone), other agent hosts.
- Rewriting roleloader in Python (the bundled Node runs it).
