# Old-School Programming (OSP)

OSP is a governance layer for AI-assisted work: role definitions, skills, hooks,
documents, work logs, and a cross-session board. It has **no server, database,
web console, or terminal CLI**. Orca (or another host) executes work; OSP records
what happened, gates what counts as done, and keeps the teaching discipline.

## What remains

- `roles/<id>/` — `SOUL.md` (persona + skills) and `SKILL.md` (procedure); worklogs live in `.osp/roles/<id>/worklog.jsonl`.
- `skills/` — the workflow contracts and 37 skills.
- `.trae/hooks.json` — host hooks calling `scripts/osp_hook.py` by absolute path.
- `.osp/commit-request.json` + Git hooks — the file-based commit gate.
- `docs/` — Plan / ADR / Spec / PRD / TRD pipeline and templates.
- `.osp/kanban.md` — the cross-session board.
- `scripts/osp_install.py` — one-time project wiring (hooks + Git hooks + config).
- `scripts/osp_package.py` — the Trae / Claude Code / Codex plugin package.

## Install as one plugin

The repository is the OSP bundle. Install it with your agent's native command;
no official marketplace listing is required. `user` means machine-wide,
`project` means this repository, and `user-only` means the host has no native
project-level install.

| Host | Scope | Install |
|---|---|---|
| Claude Code | user/project | `/plugin marketplace add ggbond-quantum/old-school-programming`, then `/plugin install old-school-programming@old-school-programming`; add `--scope project` for project scope |
| CodeBuddy | user/project | `codebuddy plugin marketplace add ggbond-quantum/old-school-programming`, then `codebuddy plugin install old-school-programming@old-school-programming --scope user`; use `--scope project` for project scope |
| Codex CLI | user/project | `codex plugin marketplace add ggbond-quantum/old-school-programming`, then `/plugins`; project scope uses the committed `.agents/plugins/marketplace.json` |
| Cursor | user/project | `/add-plugin old-school-programming`; project scope through the plugin UI |
| GitHub Copilot | user | `copilot plugin marketplace add ggbond-quantum/old-school-programming`, then `copilot plugin install old-school-programming@old-school-programming` |
| Factory Droid | user | `droid plugin marketplace add https://github.com/ggbond-quantum/old-school-programming`, then `droid plugin install old-school-programming@old-school-programming` |
| Gemini CLI | user-only | `gemini extensions install https://github.com/ggbond-quantum/old-school-programming` |
| Qwen Code | user/project | `qwen extensions install ggbond-quantum/old-school-programming`; add `--scope project` for project scope |
| Kimi Code | user-only | `/plugins install https://github.com/ggbond-quantum/old-school-programming` |
| Hermes Agent | user-only | `hermes plugins install ggbond-quantum/old-school-programming --enable` |
| OpenCode | user/project | Follow [.opencode/INSTALL.md](.opencode/INSTALL.md); it links the bundle skills into project or user skill directories |
| DeepSeek Harness (DSH) | user/project | Follow [.dsh/INSTALL.md](.dsh/INSTALL.md); DSH loads Agent Skills from `.agents/skills`. `dsh plugin` is for Cordis/npm plugins, not this Python bundle |
| Trae / Trae CN | user-only | `python scripts/osp_package.py --install` (local plugin) |
| Agent Plugins hosts | user | `npx plugins add ggbond-quantum/old-school-programming` |

After the host install, run `/osp-init` in the project. It records `osp_root` in
`.osp/install.json`, builds the project state, and activates the project hooks.
The SessionStart hook injects `OSP_ROOT` so `scripts/...` and `templates/...`
resolve against the bundle rather than the project root.

### Migrating a legacy plugin copy

Existing Trae/Claude plugin copies are detected by the installer. Review the
absolute paths, then remove them explicitly:

```bash
python scripts/osp_install.py --target . --remove-legacy-plugin --confirm-legacy-removal
```

Nothing is deleted without both flags. Install the new bundle for the host
first, then remove the legacy copy.

## One-time project wiring

```bash
python scripts/osp_install.py --target <project> \
  [--scope project|user] [--agents auto|all|<list>] [--user-hooks] [--seed-roles]
```

Project scope is the default. It merges OSP entries into the selected host hook
configs (Trae by default; Codex, Gemini, Qwen, and Factory when selected),
installs `.git/hooks/pre-commit`, `commit-msg`, and `post-commit`, and writes
`.osp/config.json` and `.osp/install.json`. Plugin-native hosts (Claude Code and
Cursor) are recorded but not double-written. User scope writes no project state
or Git hooks; `--user-hooks` opts into user-level hook files for hosts that have
one. Roles are not seeded unless `--seed-roles` is passed. It never starts a
server, creates a venv, edits PATH, or opens a port.
`--uninstall` removes managed hooks and keeps roles, docs, the board, and work
logs.

## Daily workflow

```text
/osp-init  →  /osp-triage  →  role work  →  commit request  →  JSONL work log
```

- `/osp-init` builds `.osp/` state, the directory structure map, the capability
  inventory, and the receipt.
- The workflow skills select roles by reading `roles/<id>/SOUL.md` and
  `SKILL.md`, write `.osp/plan.md`, and record the session; the shared
  contracts live in `skills/osp-workflow/` (`protocol.md` and its sibling
  theme files).
- Work is committed only through `.osp/commit-request.json` plus the Git hooks.
- After the commit, append one JSON line to `.osp/roles/<id>/worklog.jsonl`.

There is no `osp` or `roleloader` command, no `osp serve`, no localhost port, and
no browser console.

## External tools

Before planning, read `.osp/capabilities.md`. It lists each detected agent's
installed skills, plugins, and MCP servers by name and description; there is no
fixed domain table. The full inventory lives in a large JSON file — do not read
it whole. Query it with
`python scripts/osp_capabilities.py --find <text> [--agent <id>] [--kind
skills|plugins|mcps]`, which prints only bounded matches. Match the task by name
and description, preferring an MCP, then a functionally non-overlapping plugin
or skill, then the OSP fallback. An overlapping method spec is not a dependency.
Record `capability`, `tool`, `fallback`, and `required|optional` in
`.osp/plan.md`. Serena is optional: use it for symbol-level code intelligence
when installed, otherwise read files and grep.

## Roles

Every role is a directory:

```text
roles/<id>/
├── SOUL.md            # persona, identity, principles, skills table
└── SKILL.md           # activation and procedure

.osp/roles/<id>/
├── worklog.jsonl      # append-only ledger
└── worklog.lock       # ignored
```

Read the files directly. The folder name is the role id. A display rename edits
`name`/`title` in `SOUL.md`; an id change is an explicit manual migration, never
an implicit edit.

A row in a role's `## Skills` table is a responsibility extension, not a tool
whitelist; any role may use any capability in `.osp/capabilities.md`.

## Work logs

`.osp/roles/<id>/worklog.jsonl`, one object per line:

```json
{"date":"YYYY-MM-DD","summary":"what changed","files":["a","b"],"commit_hash":"<hash>","session":"docs/specs/<file>.md"}
```

Role definitions live in `roles/`; worklogs live in `.osp/roles/`. `.osp/roles.db`
is frozen legacy data and is no longer written.

## Commit and evidence gates

1. Write `.osp/commit-request.json` with `role`, `session`, `message`, `files`,
   `evidence`, and `status: "pending"`.
2. The main agent reviews the evidence and changes `status` to `"approved"`.
3. Stage exactly the listed files and run `git commit`. The Git hooks:
   - `pre-commit` rejects a missing/pending request, empty evidence, or a file
     mismatch;
   - `commit-msg` rejects a message that differs from the request;
   - `post-commit` archives the request under `.osp/commit-history/`.

The evidence gate is separate: the Stop hook reads `.osp/plan.md` and refuses a
wrap-up while `- [ ]` criteria remain. OBSERVING/ARMED, reason codes, and
`/osp-why` are unchanged.

## Board and documents

`.osp/kanban.md` is the canonical board (`backlog | doing | blocked | done`).
Edit it directly; a `done` move requires every `- [ ]` criterion in the row's
Spec to be checked.

The document pipeline stays in `docs/`: Plans, ADRs, Specs, PRDs, and TRDs, with
templates under `templates/` and size tiers in [docs/README.md](docs/README.md).

## Module analysis

Import-graph and partition analysis live in the standalone **TopoCodology**
project (`topo graph`, `topo eval`). OSP does not import or ship an analyser.

## Testing

```bash
uv run pytest -q
python evals/run_evals.py
```

The Node/console/server/runtime suites are gone with the runtime.

## Repository layout

```text
roles/                         # role definitions (SOUL.md, SKILL.md)
skills/                        # 37 skills + the osp-workflow contracts
scripts/
├── osp_hook.py                # standalone host hook dispatcher
├── osp_commit_gate.py         # pre-commit / commit-msg / post-commit gate
├── osp_install.py             # project wiring (hooks + Git hooks)
├── osp_package.py             # plugin package
├── osp_init.py                # L0 state + structure map + capabilities
├── osp_bootstrap.py           # setup/verify contract
├── osp_board.py               # optional internal board helper
└── osp_capabilities.py        # capability scan
templates/                     # Plan / ADR / Spec / PRD / TRD templates
rules/osp-core.md              # always-on standing orders
docs/                          # durable documents
evals/                         # hook policy cases
.osp/                          # state, board, docs context, commit requests
.osp/roles/                    # JSONL work logs
```

## Removed with the runtime

- FastAPI/uvicorn server, SQLite role index, `/api/*`, port 6677.
- `osp` umbrella CLI and `scripts/roleloader.mjs`.
- TypeScript console.
- Windows exe/runtime installer and its PyInstaller build.

See the decisions: [remove console](docs/adr/2026-12-01-remove-console.md),
[remove runtime and CLI](docs/adr/2026-12-01-remove-runtime-cli.md), and
[extract module analysis](docs/adr/2026-12-01-module-analysis-split.md).
