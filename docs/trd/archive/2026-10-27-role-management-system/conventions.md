# Conventions — OSP role management system

## Code-writing conventions

### Naming

| Area | Rule | Good | Bad |
|---|---|---|---|
| Role id | lowercase hyphenated slug, stable by default; changes only through the explicit migration tool | `architect`, `r-analyst` | `BMAD_Architect`, `winston` |
| Python modules/files | `snake_case.py`, one responsibility | `api_commits.py`, `db.py` | `utils.py`, `helpers.py` |
| Python functions/vars | `snake_case` | `load_activation_bundle()` | `LoadBundle()` |
| TypeScript files | lowercase hyphenated, one view per file | `worklog-constellation.ts` | `WorklogConstellation.ts` |
| TypeScript functions/vars | `camelCase`, types `PascalCase` | `drawGraph()`, `GraphNode` | `draw_graph()` |
| SQL tables/columns | plural tables, `snake_case` | `commit_requests`, `role_id` | `CommitRequest` |
| JSON keys | `snake_case` everywhere (API + TOML) | `commit_hash`, `role_id` | `commitHash` |
| CSS classes | `kebab-case`, prefixed by view | `constellation-tooltip` | `tooltip2` |

### Role lifecycle

- `[role].id` and `roles/<id>/` are fixed by hand and must match; never edit one without the other.
- Display fields (`name`, `title`, `icon`, `role`, `identity`, `communication_style`, `principles`) may change in place; work logs follow `role_id` and render the current name. A display rename is an edit plus `sync` — never a database migration.
- A removed package is marked `active = 0` by `sync`; its logs remain queryable by the old id. Delete+create is retirement, never a rename.
- An id change uses only the explicit migration: `osp role-rename <old> <new> [--project <id|path>] [--dry-run] [--yes]` or `node scripts/roleloader.mjs rename-role ...`. It backs up `roles/<old>` and `.osp/roles/<old>` under `.osp/migrations/<timestamp>-<old>/`, holds `.osp/roles.migration.lock`, moves the package and ledger, rewrites `[role].id`/`SKILL.md`, and calls `POST /api/roles/{old}/rename`; files roll back if the DB call fails.
- Migration rules: project roles only (runtime roles 409); invalid or same id 400, unknown old 404, existing target 409; one transaction moves menus, work logs, and commit requests and records a `role_events` `id_rename` row; `workflow_runs` is frozen history and is never rewritten; a dry run changes nothing.
- No aliases: after migration the old id returns 404 and historical work logs show the new id. The commit is still made by the normal request/approve gate.

### Formatting

- Python: 4 spaces, one blank line between functions, no line over 100 chars where practical.
- TypeScript: 2 spaces, semicolons, double quotes for strings, explicit return types on exported functions.
- TOML: `[role]` first, then `[activation]`, then `[[menu]]`; two-space indent inside arrays.
- SQL: keywords uppercase, one clause per line for statements longer than one line.
- JSONL work logs: one object per line, keys in the order `date, summary, files, commit_hash, run_id, session`; `run_id` is legacy frozen data and `session` is the grouping key.

### Runtime and project configuration

| Rule | Detail |
|---|---|
| Config keys | `snake_case` JSON: `runtime.json` → `version`, `port`, `python`; `projects.json` → `version`, `projects[]` with `id`, `name`, `root`, `added_at`; `.osp/config.json` → `project_id`, `runtime_dir`; `.osp/install.json` → `version`, `host`, `files` |
| Port authority | `runtime.json` is the only place a port is stored; project config never carries one |
| Absolute paths | Configs and the registry store absolute paths; a relative value is normalised when read, never written back as relative |
| Atomic writes | Serialise, write `<file>.tmp`, then `os.replace`; never edit `runtime.json` or `projects.json` in place |
| Project ids | Directory-name slug; collisions append `-2`, `-3`; no hashing or checksum |
| Project isolation | One database and one connection per project, closed in lifespan shutdown; no path may cross from one project root into another |
| Installer | `scripts/osp_install.py` is standard library only (`argparse`, `json`, `shutil`, `subprocess`, `sys`); pass argument arrays, never a shell string; add no dependency |
| Hooks merge | Back up an existing `hooks.json` (`hooks.json.bak-<timestamp>`); rewrite every OSP hook command in place to the literal `osp hook`, including legacy `<project>/scripts/osp_hook.py` commands; append the repo groups only for events that have no OSP command; never delete user entries; `--force` overwrites managed files. Install then runs the literal verb from a temp cwd and fails loudly (`InstallError`) when `osp` cannot be resolved |
| Hook failures | `server/hooks.py` (run through `osp hook`) appends exceptions to `<project>/.osp/hook-errors.log` and still exits 0 (the host flow stays safe); `scripts/osp_hook.py` is only the dev shim that delegates to the same dispatcher; a missing contract is a normal pass-through, not an error |
| `.gitignore` | Append one marked block, idempotently; never rewrite the user's rules |
| Uninstall | `--uninstall-project` removes installed plugin, scripts, and config; it keeps `roles/`, `docs/`, and `.osp/kanban.md` |

### Installer and bundle (M6)

| Rule | Detail |
|---|---|
| Artifact | `build/osp-setup.exe` only, built by `scripts/build_installer.py` (PyInstaller one-file, `--windowed`, tkinter wizard); no Inno Setup, NSIS, or MSI/WiX |
| Build output | `build/` is gitignored; the exe, `build/payload/`, caches, and PyInstaller work directories are regenerable and never committed |
| Payload paths | Stage `build/payload/` and install `<install>/payload/`: repo assets (`server/`, `console/dist/`, `roles/`, `templates/`, `scripts/`, `.trae/`, `cli/osp.py`), bundled Python 3.12, `uv.exe`, `node.exe` + licenses, vendored `fastapi`/`uvicorn` |
| Install-time network | None. The installer creates `.venv` with the bundled `uv venv --clear --python <bundled python>` and copies the vendored packages; downloads happen once at build time and are cached (`--skip-download`) |
| Reinstall | Back up the complete tree to a same-parent `.osp-install-*` workspace before mutation; never rename the install root. Clean and copy managed payload in place, run real-root `uv venv --clear`, refresh packages/shims/fallbacks/runtime metadata, restore the complete backup on failure, and remove the workspace after success or successful recovery; preserve the registry, non-managed data, and existing port unless explicitly replaced |
| Registry writes | `HKCU` only: `Environment\Path` and the `Uninstall\OSP` key. Never HKLM, never admin, never a machine-wide install |
| PATH | Append `<install>\bin` to `HKCU\Environment\Path` exactly once (case-insensitive compare, after existing entries); `--no-path` skips it; uninstall removes exactly that entry |
| Shims | `bin\osp.cmd` runs the install `.venv` Python on `cli/osp.py` and locates `<install>` from its own path; `bin\python.cmd` forwards to the bundled Python for project hooks; `bin\node.exe` runs the bundled `roleloader.mjs`; never edit a system Python/Node |
| Licenses | Ship `payload/licenses/` for Python, Node, and uv; the build fails when a required license is missing |
| Build flags | `--skip-download` reuses cached downloads, `--no-exe` stages `build/payload/` only, and `--silent --dir <tmp> --no-path` is the headless test install |
| Uninstall | Remove the install tree, the PATH entry, and the HKCU uninstall key; never touch project `roles/`, `docs/`, `.osp/kanban.md`, or `.osp/roles/` |

### Examples

```python
# server/commits.py
def approve_request(conn, request_id, note=""):
    """Commit exactly the files listed on an approved request."""
    ...
```

```typescript
// console/src/worklog-list.ts
export function renderWorklogList(container: HTMLElement, logs: Worklog[]): void {
  ...
}
```

```toml
[[menu]]
code = "CA"
description = "Produce the architecture spine"
skill = "osp-architecture"
```

## Prohibitions

- **No new features while a test is red.** Fix the failing step first.
- **No rewrite of working code.** Extend it in place; do not rename without cause.
- **No ORM, no React/Vue, no bundler.** stdlib `sqlite3` and plain DOM/Canvas.
- **No new dependency** without approval; the allowed set is FastAPI, uvicorn, pytest, httpx (dev), TypeScript (dev).
- **No `git push`, `git reset --hard`, `git checkout --`, `git clean`, or `--no-verify`.** The commit gate runs `git add -- <files>` and `git commit -m` only.
- **No hashing/checksum operations** unless explicitly requested; layout seeds use a simple character-sum, not a cryptographic hash.
- **No run lifecycle.** `workflow_runs` is frozen historical data; `request` and `log` take a free-form `--session` (the active Spec path or `task:<slug>`) instead of a run id, and the board is a local file operation (`python scripts/osp_board.py`), not a server surface.
- **No shell string concatenation** for git or process commands; pass argument arrays.
- **No `shell=True`**; never interpolate user file paths into a command string.
- **No secrets in logs or JSONL.** Reject `.env`, keys, and tokens at the commit gate.
- **No remote access.** Bind `127.0.0.1`; never `0.0.0.0`.
- **No second server per project.** One instance and one port serve every registered project; projects are addressed with `?project=<id>`.
- **No install-time network, no HKLM writes, no committed build artifacts.** The installer is per-user and offline; `build/` stays untracked.
- **No silent fallbacks.** Missing data returns an empty list and an honest receipt; it does not invent rows.

## Commands

```bash
# Python env + server
uv sync
uv run python -m server
uv run pytest

# Console (M2)
cd console && npm install && npm run build

# CLI
node scripts/roleloader.mjs status
node scripts/roleloader.mjs sync
node scripts/roleloader.mjs load architect --prompt
node scripts/roleloader.mjs rename-role architect win --dry-run
node scripts/roleloader.mjs rename-role architect win --yes
node --test tests/roleloader.test.mjs

# Machine runtime + project install (M5)
python scripts/osp_install.py --target <project> --runtime-dir <dir> --dry-run
python scripts/osp_install.py --target <project> --runtime-dir <dir> --no-venv
python scripts/osp_install.py --upgrade --runtime-dir <dir>
node scripts/roleloader.mjs status --project <id>
node scripts/roleloader.mjs serve --project <id>

# Windows installer + osp CLI (M6)
python scripts/build_installer.py                  # -> build/osp-setup.exe (network allowed once)
python scripts/build_installer.py --skip-download  # reuse cached downloads
python scripts/build_installer.py --no-exe         # stage build/payload/ only
build\osp-setup.exe --silent --dir <tmp> --no-path # headless install for tests
osp install <project> [--agent trae]  # Trae is the default and only supported agent
osp version                          # print OSP 0.2.1 without server contact
osp serve
osp status
osp projects
```

## Review checklist

- [ ] Does each changed file have one reason to exist?
- [ ] Is every new function called by something real (no speculative helper)?
- [ ] Are git operations limited to the commit gate's allowed verbs?
- [ ] Are role ids and JSON keys consistent across TOML, SQL, API, and TypeScript?
- [ ] Does every role-id change go through `osp role-rename` / `rename-role` (backup, lock, one transaction, `role_events`), never a hand-edited id, folder, or database row?
- [ ] Does every business route resolve its project through the one `?project` rule (`OSP_PROJECT` → sole project → 400 `PROJECT_REQUIRED`)?
- [ ] Does the installer stay per-user and offline, with `build/` untracked and no HKLM or install-time network?
- [ ] Does the evidence match the claim (test output, not a promise)?
