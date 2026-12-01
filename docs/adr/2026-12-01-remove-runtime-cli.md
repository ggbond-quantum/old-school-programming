# ADR: Remove the OSP runtime and terminal CLI

- Date: 2026-12-01
- Status: accepted
- Narrows: [2026-12-01 OSP scope after Orca](2026-12-01-osp-scope-after-orca.md), [2026-12-01 remove console](2026-12-01-remove-console.md)

## Context

The Orca comparison made OSP a governance layer: roles, work logs, documents,
gates, explanations, and architecture evaluation. The console is already gone
and module analysis moved to TopoCodology. What remains executable is a local
FastAPI server, a SQLite index, the `osp` umbrella CLI, and the
`roleloader.mjs` terminal client. The author does not use the OSP terminal and
wants only the durable content and data: role packages, the other skills, work
logs, the commit/evidence gates, the document pipeline, and the kanban.

The terminal layer also owns the current commit gate: a role posts a request,
the server stores a content snapshot, and an approval runs git. That is a lot of
machinery for a single-user repository. The same guarantees can be expressed as
files plus hooks:

- work logs are already append-only JSONL;
- the evidence gate already runs in the Stop hook;
- a commit request can be a committed/pending JSON file;
- a Git pre-commit hook can verify the staged files and evidence before git
  creates the commit.

## Decision

1. **Remove the runtime and terminal CLI.** Delete `server/`, `cli/osp.py`,
   `scripts/roleloader.mjs`, the `roleloader` skill, FastAPI/uvicorn/httpx
   dependencies, and the server/CLI tests.
2. **Hooks become standalone.** `scripts/osp_hook.py` owns the dispatcher
   (SessionStart, PreToolUse, PostToolUse, Stop) with no server import.
   `.trae/hooks.json` calls `python "<repo>/scripts/osp_hook.py"` by absolute
   path. The evidence gate, OBSERVING/ARMED, reason codes, and honest
   degradation are unchanged.
3. **Work logs are JSONL data.** The canonical ledger is
   `roles/<id>/worklog.jsonl`, one JSON object per line with `date`, `summary`,
   `files`, `commit_hash`, and `session`. `.osp/roles/` and `.osp/roles.db` are
   frozen legacy data, not written by OSP.
4. **Commit gate becomes a Git hook.** A role writes
   `.osp/commit-request.json` (`role`, `session`, `message`, `files`,
   `evidence`, `status: pending`). The main agent reviews and sets
   `status: approved`. `scripts/osp_commit_gate.py` is installed as
   `.git/hooks/pre-commit`, `commit-msg`, and `post-commit`:
   - pre-commit requires an approved request, non-empty evidence, and staged
     files exactly matching the request;
   - commit-msg requires the message to match the request;
   - post-commit archives the request under `.osp/commit-history/`.
   The evidence gate (Stop hook) remains separate.
5. **Kanban and documents stay files.** `.osp/kanban.md`, `docs/`, and the
   document templates remain canonical. `scripts/osp_board.py` may remain as an
   internal helper for skills, but there is no `osp`/`roleloader` terminal
   surface.
6. **Distribution shrinks.** The Windows exe/runtime installer is removed with
   the server. `scripts/osp_install.py` is reduced to project wiring: merge
   `.trae/hooks.json`, install the Git hooks, write `.osp/config.json`, and
   optionally seed roles. `scripts/osp_package.py` remains the plugin packager.

## Alternatives considered

- **Keep the API-only server** — rejected: it still needs a launcher, a DB, and
  a terminal or HTTP client for every write; the requested product is files.
- **Keep roleloader but hide the `osp` wrapper** — rejected: the terminal
  surface remains and still duplicates Orca.
- **Keep gates as documentation only** — rejected: the user explicitly kept
  the commit/evidence gates.
- **Move the gate to a Trae-only shell matcher** — rejected: Git hooks work for
  agent and manual commits alike and are testable.

## Consequences

- Positive: no server, database, venv, port, or CLI to maintain; OSP becomes a
  portable content + hooks package; work logs and requests are diffable files.
- Negative / costs: no queryable work-log API; the commit gate must be
  installed per repository; role/activation listing is file reading; existing
  runtime installations and SQLite data are legacy.
- Risks: a missing Git hook silently removes the commit gate; the installer and
  docs must make hook wiring explicit and verifiable. The evidence gate still
  depends on the host running the OSP hooks.
- Follow-ups: rewrite the runtime-dependent skills, update README/TRD/PRD,
  remove the Windows installer build, and reinstall the Trae plugin.
