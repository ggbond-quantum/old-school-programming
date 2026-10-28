# Plan: Role system M6 — Windows installer, offline payload, `osp` CLI

- Date: 2026-10-28
- Status: completed
- Related: Spec docs/specs/2026-10-28-role-system-m6.md; PRD docs/prd/2026-10-27-role-management-system/ (F15); TRD docs/trd/2026-10-27-role-management-system/; ADR docs/adr/2026-10-28-machine-runtime-multi-project.md

## Goal

Ship a double-clickable Windows installer that needs no prerequisites: the user picks an install directory, the installer lays down the machine runtime, creates a uv environment from a bundled Python and vendor packages, adds an `osp` CLI (plus `node`/`python` fallbacks) to the per-user PATH, and registers an uninstaller. Everything below `build/` is generated and untracked.

## Decisions (user-confirmed)

- Installer: PyInstaller one-file `build/osp-setup.exe` with a tkinter wizard (no Inno/NSIS).
- Dependencies: fully offline payload — bundled uv, portable Node, managed Python, vendored fastapi/uvicorn packages.
- Scope: current user, no admin; default `%LOCALAPPDATA%\Programs\OSP`; HKCU PATH.
- CLI: one `osp` command; the existing `roleloader`/`osp_board` stay as internal implementations.
- `build/` is gitignored.

## Architecture

Installed layout (`<install>` = the machine runtime from M5 plus the CLI):

```
<install>/
├── server/ console/dist/ roles/ templates/ scripts/ .trae/
├── .venv/                 # created by uv from the bundled Python, offline
├── runtime.json projects.json
├── payload/               # bundled python, vendor site-packages, uv.exe, node.exe, licenses
├── cli/osp.py             # umbrella CLI (stdlib + server API calls)
├── bin/osp.cmd python.cmd node.exe uv.exe
└── uninstall.exe          # or osp-setup.exe --uninstall
```

- The installer copies the payload, runs `uv venv --python <bundled python>`, copies the vendored packages into `.venv/Lib/site-packages`, and writes `runtime.json` (version/port/python) + an empty `projects.json`.
- `<install>\bin` is appended to `HKCU\Environment\Path` once (idempotent). `osp.cmd` calls `cli/osp.py` with the venv interpreter; `python.cmd` shims the bundled Python so project hooks (`python scripts/osp_hook.py`) work without a system Python; `node.exe` keeps `roleloader.mjs` usable anywhere.
- `osp` subcommands: `install <project>` (wires a project: `.trae`, thin scripts, roles seed, hooks merge+backup, `.osp/config.json`, registry), `serve`, `status`, `stop`, `projects`, plus `roles|board|board-add|board-move|run-start|run-close|request|requests|approve|reject|log` delegating to the bundled `roleloader.mjs`.
- Uninstall removes the install tree, the PATH entry, and the HKCU uninstall key; project data (`roles/`, `docs/`, `.osp/kanban.md`, `.osp/roles/`) is never touched.

## Build pipeline

`scripts/build_installer.py` (stdlib orchestrator; build-time network allowed once):

1. Stage `build/payload/`: repo assets (`server/`, `console/dist/`, `roles/`, `templates/`, `scripts/`, `.trae/`), `cli/osp.py`, bundled Python (uv-managed 3.12 or the official embeddable), `uv.exe`, `node.exe` + license, vendored `fastapi`/`uvicorn` packages (installed with uv into a staging dir).
2. `uv pip install` PyInstaller into a build venv; run PyInstaller one-file with `--add-data build/payload` and `--windowed` for the installer wizard; output `build/osp-setup.exe`.
3. Supports `--skip-download` (reuse cached payload), `--no-exe` (stage only), and a silent self-test mode (`--silent --dir <tmp> --no-path`).
4. `build/` is added to `.gitignore`; nothing under it is committed.

## Scope

- In: `scripts/build_installer.py`, `cli/osp.py`, installer core `scripts/osp_setup.py`, PATH/registry helpers, `build/` ignore, tests, ADR/TRD/PRD/README.
- Out: macOS/Linux installers, code signing, auto-update, MSI, Docker (stays a later milestone), other agent hosts.

## Steps (small, runnable, verified)

1. **Docs-first (architect):** ADR installer + PATH/CLI, TRD build/install/CLI sections, PRD F15, roadmap M6, README install section, `build/` ignore note. Evidence: diffstat + greps.
2. **Installer core (dev):** `scripts/osp_setup.py` (payload copy, uv venv, vendor copy, shims, PATH merge/remove via winreg, uninstall key, silent mode) + `cli/osp.py` (subcommands, API/roleloader delegation) + tests. Evidence: pytest green.
3. **Build + package (engineer):** `scripts/build_installer.py`, PyInstaller spec, payload staging, `build/osp-setup.exe`; live smoke: silent install to a temp dir, `osp status` from another cwd, `osp install` a temp project, serve/board, uninstall leaves project data. Evidence: build output + command transcript.
4. **Write-back (reviewer):** check every criterion, `python scripts/osp_init.py`, kanban row `done`, keep the running server (not started by this workflow).

## Completion criteria

- [x] M6 C1 `python scripts/build_installer.py` produces `build/osp-setup.exe`; `build/` is gitignored
- [x] M6 C2 The installer is per-user (no admin), default `%LOCALAPPDATA%\Programs\OSP`, directory choosable
- [x] M6 C3 Offline payload: bundled Python + uv + Node + vendored packages; install creates `.venv` with no network
- [x] M6 C4 `bin\osp.cmd`, `python.cmd`, `node.exe` + idempotent HKCU PATH entry; `osp` works from any cwd
- [x] M6 C5 `osp install/serve/status/stop/projects` + roleloader-backed verbs; `osp install` wires a project and the machine server serves it
- [x] M6 C6 Uninstall removes files/PATH/uninstall key and keeps project data
- [x] M6 C7 ADR/TRD/PRD F15/roadmap M6/README synced; tests and live smoke recorded

## Evidence

- Tests: `uv run pytest -q` 110 passed; `node --test` 25 passed; 10 build-staging tests.
- Artifact: `build/osp-setup.exe` 87.58 MB; staged payload 202.49 MB (Python 3.12, uv, Node, vendored fastapi/uvicorn, licenses); `build/` is gitignored (`git status` shows none).
- Silent install (PyInstaller one-file, `--no-path --port 6685`): exit 0; `.venv` created from the bundled Python; `import fastapi, uvicorn, pydantic_core` ok; shims `osp.cmd`/`python.cmd`/`node.exe`/`uv.exe` present.
- Live CLI from `%TEMP%`: `osp status` (exit 1, not running) → `osp serve` → `osp install <demo>` → `osp projects` → `osp board` (delegated to bundled Node) → `osp stop`.
- PATH live test: install appended `<install>\bin` once and preserved existing entries; `osp` resolved from PATH in another cwd; uninstall removed the entry, restored the original PATH exactly, removed the install tree (retrying cleanup) and the HKCU uninstall key, and kept the demo project's `roles/`, `.osp/kanban.md`, `docs/`.
- Commits: architect `1625d4f`, dev `62d4dd2` + `37d5b07`, engineer `a696afd`.
- Follow-up: the one-file build uses a generated runtime hook to point venv creation at the installed payload; moving that default into `osp_setup.install()` (install/payload) would remove the hook.

## Risks

- PyInstaller one-file + large payload is slow and may trigger AV → keep a staged-mode fallback (`build/payload` + `osp-setup.cmd`) and document it.
- PATH edits are user-visible → idempotent append, exact removal on uninstall, `--no-path` for tests.
- Bundled Node/Python licenses → ship LICENSE files in `payload/licenses`.
- Build-time network can fail → cache the payload and support `--skip-download`.
- Existing Node/Python on PATH → append after existing entries; shims only fill gaps.

## Refs

- Spec: docs/specs/2026-10-28-role-system-m6.md
- ADR: docs/adr/2026-10-28-machine-runtime-multi-project.md (runtime layout reused)
