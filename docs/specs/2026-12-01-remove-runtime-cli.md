# Spec: Remove the OSP runtime and terminal CLI

- Date: 2026-12-01
- Status: satisfied
- traces_to: ADR docs/adr/2026-12-01-remove-runtime-cli.md
- Tech refs: TRD docs/trd/archive/2026-10-27-role-management-system/architecture.md

## Background

The local FastAPI server, SQLite index, `osp` CLI, and `roleloader.mjs` exist to
serve roles, work logs, and the commit gate. The console is already removed; the
author does not want the terminal layer. This Spec replaces the runtime with
files plus hooks and keeps roles, skills, work logs, gates, documents, and the
board.

## Target state

**Remove:** `server/`, `cli/osp.py`, `scripts/roleloader.mjs`,
`skills/roleloader`, server/CLI tests, FastAPI/uvicorn/httpx dependencies, the
Windows exe/runtime installer, and terminal commands from current docs/skills.

**Keep:** `roles/<id>/` packages and `worklog.jsonl`; all other skills;
`docs/` and templates; `.osp/kanban.md`; the evidence gate, OBSERVING/ARMED,
reason codes, and `osp-why`; `scripts/osp_hook.py`, `scripts/osp_board.py`,
`scripts/osp_init.py`, `scripts/osp_bootstrap.py`, and `scripts/osp_package.py`.

## Contracts

### Hooks

- `scripts/osp_hook.py` is the complete dispatcher (no server import). It reads
  one JSON payload on stdin and always exits 0.
- `.trae/hooks.json` commands call `python "<repo>/scripts/osp_hook.py"` by
  absolute path. The installer writes and verifies that command.
- The Stop hook keeps the evidence gate; Pre/PostToolUse keep boundary, deps,
  hash, state, and ledger behavior.

### Work logs

- Canonical ledger: `roles/<id>/worklog.jsonl`, append-only.
- Record shape: `{"date","summary","files","commit_hash","session"}`.
- `.osp/roles/` and `.osp/roles.db` are legacy frozen data; no OSP code writes
  them.
- There is no work-log HTTP API and no `roleloader log` command.

### Commit gate

- Request file: `.osp/commit-request.json` with `role`, `session`, `message`,
  `files` (exact staged paths), `evidence` (non-empty), and `status`.
- The main agent sets `status: "approved"` after review.
- `scripts/osp_commit_gate.py` supports `pre-commit`, `commit-msg`, and
  `post-commit`:
  - pre-commit: approved request, non-empty evidence, staged files exactly match
    `files` (normalized, sorted);
  - commit-msg: the message matches `message`;
  - post-commit: move the request to `.osp/commit-history/<timestamp>.json`.
- Missing/invalid request blocks the commit with `OSP_COMMIT_GATE` and a
  resolution path. Manual and agent commits are both covered once the hooks are
  installed.
- `scripts/osp_install.py` installs the three Git hooks idempotently.

### Kanban and docs

- `.osp/kanban.md` stays canonical; the done gate remains "all Spec criteria
  checked". Skills may use `scripts/osp_board.py` as an internal helper or edit
  the file directly; there is no `osp board` command.
- The document pipeline stays `docs/` + templates + `osp-doc`.

## Removal inventory

| Surface | Files | Action | Verification |
|---|---|---|---|
| Server | `server/*.py` | delete | no imports of `server` remain |
| Terminal CLI | `cli/osp.py` | delete | no `osp` command references |
| Roleloader | `scripts/roleloader.mjs`, `skills/roleloader/` | delete | no `roleloader` references in active code/skills |
| Hooks shim | `scripts/osp_hook.py` (current shim), `server/hooks.py` | move dispatcher into `scripts/osp_hook.py` | hook payload tests pass without `server` |
| Dependencies | `pyproject.toml`, `uv.lock` | remove fastapi/uvicorn/httpx | `uv lock`; pytest passes |
| Server/CLI tests | `tests/test_api_roles.py`, `test_projects.py`, `test_commits.py`, `test_commit_requests_api.py`, `test_worklogs.py`, `test_role_*.py`, `test_db.py`, `test_activation.py`, `test_orchestration.py`, `test_osp_cli.py`, `test_cli_rename.py`, `roleloader.test.mjs` | delete | pytest/node suites pass |
| Commit gate | new `scripts/osp_commit_gate.py`, `tests/test_commit_gate.py` | add | approved request commits; missing/extra files block |
| Work logs | docs/skills; existing `roles/*/worklog.jsonl` | keep JSONL, remove DB writes | sample append documented |
| Installer | `scripts/osp_install.py`, `scripts/osp_setup*.py`, `scripts/build_installer.py`, installer tests | reduce to wiring + Git hooks; remove exe/runtime packaging | install/uninstall tests |
| Docs/skills | README, docs/README, TRD, PRD, skills | remove server/CLI/roleloader commands; describe files + hooks | reference sweep |

## Ordered steps

1. Copy the dispatcher into `scripts/osp_hook.py`, delete the shim/server
   dependency, and update hook tests.
2. Add `scripts/osp_commit_gate.py` with unit tests for pre-commit, commit-msg,
   and post-commit.
3. Remove `server/`, `cli/`, `roleloader`, and server/CLI tests; update
   `pyproject.toml` and `uv.lock`.
4. Rewrite runtime-dependent skills (`osp-workflow`, `osp-status`, `osp-help`,
   `osp-customize`, `osp-party-mode`, `osp-project-context`,
   `osp-retrospective`, `osp-init`, `osp-board`, `osp-sprint-planning`).
5. Reduce the installer to hook wiring + Git hooks; delete the Windows runtime
   installer/build.
6. Update README/docs/TRD/PRD; run the full suites and `osp_init`.

## Acceptance criteria

- [x] C1 No `server/`, `cli/`, `scripts/roleloader.mjs`, or `skills/roleloader` remains; no active code imports them.
- [x] C2 `scripts/osp_hook.py` runs the four hook events with no server import; the evidence gate and OBSERVING/ARMED behavior are unchanged.
- [x] C3 `.trae/hooks.json` calls `scripts/osp_hook.py` by absolute path; the installer writes and verifies it.
- [x] C4 `scripts/osp_commit_gate.py` blocks a commit without an approved matching request and allows one with it; Git pre-commit/commit-msg/post-commit are installed idempotently.
- [x] C5 Work logs are appended to `roles/<id>/worklog.jsonl`; no code writes `.osp/roles/` or `.osp/roles.db`.
- [x] C6 Skills and current docs contain no active `osp`/`roleloader`/server commands.
- [x] C7 `uv run pytest -q` passes; `osp_init` runs; no Node test suite is required for OSP.
- [x] C8 The plugin package still builds with skills/roles/templates/rules/scripts and no server/cli payload.

## Evidence

- `server/`, `cli/`, `scripts/roleloader.mjs`, and `skills/roleloader/` are
  deleted; no active code imports them.
- `uv run pytest -q` → `66 passed in 36.11s`.
- `python evals/run_evals.py` → `17 passed / 0 failed`.
- `python scripts/osp_install.py --target . --no-seed-roles` → hook verification
  `PASS`; `.trae/hooks.json` calls
  `python "E:/Projects/old-school-programming/scripts/osp_hook.py"`; Git
  `pre-commit`, `commit-msg`, and `post-commit` are installed.
- `python scripts/osp_commit_gate.py --stage pre-commit` exits 1 with
  `OSP_COMMIT_GATE: no .osp/commit-request.json` (the gate fails closed).
- `python scripts/osp_init.py` → 104 files across 11 directories (build/ and console/ are gone).
- `git diff --check` passes; the only remaining runtime strings are explicit
  retirement notes in `README.md` / `docs/README.md` and historical docs.

## Out of scope

- Deleting legacy `.osp/roles/`, `.osp/roles.db`, or installed runtimes.
- A replacement UI or Orca panel.
- Changing the role package schema, kanban format, or document templates.
- Publishing to PyPI or a plugin marketplace.
