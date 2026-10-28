# ADR: A per-user offline Windows installer ships the machine runtime and an `osp` CLI

- Date: 2026-10-28
- Status: accepted

## Context

ADR [2026-10-28-machine-runtime-multi-project](2026-10-28-machine-runtime-multi-project.md) made the runtime machine-level: one server instance at a custom `--runtime-dir` serves every project through `projects.json` and `?project=<id>`. That decision still assumes a developer checkout. To install it today a person must:

- clone this repository (the assets come from the root copies);
- have Python 3.12 and `uv` to build the runtime `.venv`, or fall back to `venv` + pip and a network install;
- have Node.js 24 because `scripts/roleloader.mjs` and the thin per-project `scripts/roleloader.mjs` are ESM Node programs;
- run `python scripts/osp_install.py` in a terminal for the runtime and again per project.

The project hooks add a second prerequisite: `.trae/hooks.json` runs `python scripts/osp_hook.py`, so a machine with no system Python silently degrades or blocks in ARMED mode. Someone who wants OSP inside Trae usually has Trae and maybe Node; they do not have a Python toolchain, and "open a terminal and run two Python commands" is exactly the wall the old-school promise is supposed to remove. The blocker is packaging and prerequisites, not missing features.

M5's `scripts/osp_install.py` stays the developer path (standard library only, `--dry-run`, `--upgrade`, `--uninstall-project`). M6 adds the double-click path for everyone else.

## Decision

Ship a **PyInstaller one-file per-user Windows installer** with a tkinter wizard, and an **`osp` CLI** on PATH.

1. **Artifact.** `python scripts/build_installer.py` stages `build/payload/` and produces `build/osp-setup.exe`, a PyInstaller one-file `--windowed` executable whose tkinter wizard picks the install directory. No Inno Setup, no NSIS, no MSI/WiX. `build/` is gitignored; nothing under it is committed.
2. **Per-user, no admin.** The installer writes only under the chosen directory and `HKCU`. Default `%LOCALAPPDATA%\Programs\OSP`; the wizard lets the user choose any writable directory. No elevation prompt, no HKLM, no machine-wide state.
3. **Fully offline payload.** The exe carries `payload/`: a bundled Python 3.12 (uv-managed), `uv.exe`, a portable `node.exe` with its license, vendored `fastapi` and `uvicorn` packages, and the repo assets (`server/`, `console/dist/`, `roles/`, `templates/`, `scripts/`, `cli/osp.py`). At install time the installer runs `uv venv --python <bundled python>` and copies the vendored packages into `.venv/Lib/site-packages`. **No network at install time.** Build-time downloads happen once and are cached; `--skip-download` reuses the cache.
4. **The install directory is the machine runtime.** It holds the M5 layout plus the CLI and the payload:

   ```
   <install>/                  # default %LOCALAPPDATA%\Programs\OSP; user-chosen
   ├── server/ console/dist/ roles/ templates/ scripts/
   ├── .venv/                 # created by uv from the bundled Python, offline
   ├── runtime.json projects.json
   ├── payload/               # bundled python, vendor site-packages, uv.exe, node.exe, licenses/
   ├── cli/osp.py             # umbrella CLI
   ├── bin/osp.cmd python.cmd node.exe uv.exe
   └── uninstall.exe          # or osp-setup.exe --uninstall
   ```

   M5's `--runtime-dir` resolves to this same directory; `runtime.json` stays the only port authority and `projects.json` the registry.
5. **`osp` CLI.** One command, stdlib plus localhost API calls, with native verbs `install <project>`, `serve [--data <dir>]`, `status`, `stop`, `projects`, and delegation to the bundled `roleloader.mjs` for `roles|board|board-add|board-move|run-start|run-close|request|requests|approve|reject|log`. `osp install` wires data, config, and thin scripts only (thin `scripts/`, roles seed, `.osp/config.json`, marked `.gitignore` block, `.osp/install.json`, registry) and registers the project with the machine server; it copies no `.trae/` and merges no `hooks.json`, because the Trae plugin is installed separately by the Trae channel; `osp serve --data <dir>` registers that project and makes it the default data root (`OSP_PROJECT`), so roles, the index DB, work logs, and the board stay under that directory. The existing `roleloader` and `osp_board` remain the internal implementations.
6. **PATH.** The installer appends `<install>\bin` to `HKCU\Environment\Path` exactly once (case-insensitive comparison; appended after existing entries so a system Python/Node keeps precedence and the shims only fill gaps). `--no-path` skips the edit for tests and conservative users. Uninstall removes exactly that entry.
7. **Shims.** `bin\osp.cmd` runs `<install>\.venv\Scripts\python.exe <install>\cli\osp.py` and resolves the install directory from its own location, so `osp status` works from any cwd. `bin\python.cmd` forwards to the bundled Python so project hooks (`python scripts/osp_hook.py`) work with no system Python. `bin\node.exe` keeps `roleloader.mjs` usable anywhere. System installs are never modified.
8. **Uninstall.** The uninstaller (or `osp-setup.exe --uninstall`) removes the install tree, the PATH entry, and the `HKCU\Software\Microsoft\Windows\CurrentVersion\Uninstall\OSP` key. It never touches project data: `roles/`, `docs/`, `.osp/kanban.md`, and `.osp/roles/` stay.
9. **Build pipeline.** `scripts/build_installer.py` is a standard-library orchestrator: stage `build/payload/`; bundle Python/uv/node/vendor packages (network allowed once); create a build venv and install PyInstaller with uv; run PyInstaller one-file with the payload added; emit `build/osp-setup.exe`. `--no-exe` stages only; `--skip-download` reuses cached downloads; `--silent --dir <tmp> --no-path` drives a headless install for tests.

## Alternatives considered

- **Inno Setup / NSIS.** A mature wizard and uninstaller, but it adds a second toolchain and script language on top of Python, duplicates directory/PATH/registry logic that `scripts/osp_setup.py` must own anyway for silent tests, and still needs the payload. Rejected: one Python code path, one artifact.
- **Online bootstrap** (download Python, uv, Node, and packages during install). Smallest artifact, but it reintroduces the network and proxy failure modes the installer exists to remove, and it fails on offline or locked-down machines. Rejected: offline payload.
- **Per-project vendored runtime.** Copies code, Python, and Node into every project. It repeats the environment, bloats repositories, and upgrades N times — the pain M5 already rejected. Rejected again.
- **MSI / WiX.** Enterprise deployment features (repair, transforms, GPO) are not needed for a per-user tool, and the toolchain plus signing burden is disproportionate. Rejected for M6; a later channel can wrap the same payload.
- **npm/pipx distribution** (`npx osp install`, `pipx install osp`). Still needs a package channel and the same runtime assets; publishing before the product shape stabilises is premature. Deferred as a later channel, per the M5 ADR.

## Consequences

- Positive: a non-developer double-clicks one exe, picks a folder, and gets a working runtime, `osp`, and `python`/`node` fallbacks without prerequisites or admin. Installs and uninstalls are offline, per-user, and reversible. One runtime still serves every project, and project data stays in git.
- Negative / costs: Windows-only; a large one-file exe extracts on every start (slower first launch, more disk churn); unsigned binaries invite SmartScreen/AV friction; no auto-update, so the user reinstalls to upgrade; two installers (the M5 stdlib script and the exe) must stay behaviourally aligned; bundled Python, Node, and uv licenses must ship.
- Risks and mitigations: AV may quarantine or slow a large one-file exe → keep a staged fallback (`build/payload/` plus `osp-setup.cmd`) and document it; a duplicate or stale PATH entry → idempotent append and exact removal, `--no-path` for tests; missing licenses → `payload/licenses/` is required by the build; build-time network failure → cached downloads and `--skip-download`; an existing system Python/Node → append `bin` last and never edit system installs.
- Plugin boundary: the Trae plugin (`.trae/`, including `hooks.json`) ships through the Trae channel, not the exe; `osp install` wires data, config, and thin scripts only. The runtime and the `osp` CLI stay plugin-agnostic — they never ship, read, or write `.trae/`.
- Build artifacts: `build/` is added to `.gitignore` in the engineering slice; the exe, payload, caches, and PyInstaller work directories are regenerable and never committed.
- Follow-ups: code signing, auto-update, MSI/WiX, macOS/Linux installers, other host adapters, and Docker (now M7/future, not M6).
