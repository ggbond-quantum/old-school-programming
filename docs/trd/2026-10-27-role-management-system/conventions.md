# Conventions — OSP role management system

## Code-writing conventions

### Naming

| Area | Rule | Good | Bad |
|---|---|---|---|
| Role id | lowercase hyphenated slug, stable forever | `architect`, `osp-analyst` | `BMAD_Architect`, `winston` |
| Python modules/files | `snake_case.py`, one responsibility | `api_commits.py`, `db.py` | `utils.py`, `helpers.py` |
| Python functions/vars | `snake_case` | `load_activation_bundle()` | `LoadBundle()` |
| TypeScript files | lowercase hyphenated, one view per file | `worklog-constellation.ts` | `WorklogConstellation.ts` |
| TypeScript functions/vars | `camelCase`, types `PascalCase` | `drawGraph()`, `GraphNode` | `draw_graph()` |
| SQL tables/columns | plural tables, `snake_case` | `commit_requests`, `role_id` | `CommitRequest` |
| JSON keys | `snake_case` everywhere (API + TOML) | `commit_hash`, `role_id` | `commitHash` |
| CSS classes | `kebab-case`, prefixed by view | `constellation-tooltip` | `tooltip2` |

### Formatting

- Python: 4 spaces, one blank line between functions, no line over 100 chars where practical.
- TypeScript: 2 spaces, semicolons, double quotes for strings, explicit return types on exported functions.
- TOML: `[role]` first, then `[activation]`, then `[[menu]]`; two-space indent inside arrays.
- SQL: keywords uppercase, one clause per line for statements longer than one line.
- JSONL work logs: one object per line, keys in the order `date, summary, files, commit_hash, run_id`.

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
| Hooks merge | Back up an existing `hooks.json` to `hooks.json.bak-<timestamp>`, append only missing `osp_hook.py` entries, never delete user entries; `--force` overwrites |
| `.gitignore` | Append one marked block, idempotently; never rewrite the user's rules |
| Uninstall | `--uninstall-project` removes installed plugin, scripts, and config; it keeps `roles/`, `docs/`, and `.osp/kanban.md` |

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
- **No shell string concatenation** for git or process commands; pass argument arrays.
- **No `shell=True`**; never interpolate user file paths into a command string.
- **No secrets in logs or JSONL.** Reject `.env`, keys, and tokens at the commit gate.
- **No remote access.** Bind `127.0.0.1`; never `0.0.0.0`.
- **No second server per project.** One instance and one port serve every registered project; projects are addressed with `?project=<id>`.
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
node --test tests/roleloader.test.mjs

# Machine runtime + project install (M5)
python scripts/osp_install.py --target <project> --runtime-dir <dir> --dry-run
python scripts/osp_install.py --target <project> --runtime-dir <dir> --no-venv
python scripts/osp_install.py --upgrade --runtime-dir <dir>
node scripts/roleloader.mjs status --project <id>
node scripts/roleloader.mjs serve --project <id>
```

## Review checklist

- [ ] Does each changed file have one reason to exist?
- [ ] Is every new function called by something real (no speculative helper)?
- [ ] Are git operations limited to the commit gate's allowed verbs?
- [ ] Are role ids and JSON keys consistent across TOML, SQL, API, and TypeScript?
- [ ] Does every business route resolve its project through the one `?project` rule (`OSP_PROJECT` → sole project → 400 `PROJECT_REQUIRED`)?
- [ ] Does the evidence match the claim (test output, not a promise)?
