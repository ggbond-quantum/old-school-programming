# Spec: Role system milestone M3 — workflow dispatch and commit gate

- Date: 2026-10-27
- Status: active
- traces_to: PRD docs/prd/archive/2026-10-27-role-management-system/ (F11)
- Tech refs: TRD docs/trd/archive/2026-10-27-role-management-system/

## Background

M1 delivered the role store, API, and `roleloader`; M2 delivered the console. M3 closes the loop: `/osp-workflow` starts the server when needed, selects one or more roles from the user's prompt, dispatches one sub-agent per role, gates each commit through the main agent, writes a work log with the commit hash, closes a workflow run, and stops the server only when the workflow started it.

## Acceptance criteria

- [x] C1 `POST /api/runs` creates a `running` row with task, roles, and `server_started`; `GET /api/runs` lists newest first; `POST /api/runs/{id}/close` stores `ended_at` and the terminal status; unknown roles/runs return 404/400.
- [x] C2 `GET /api/commits/requests?status=&role_id=` lists requests newest first and `GET /api/commits/requests/{id}` returns the detail; unknown ids return 404.
- [x] C3 `roleloader` exposes `run-start`, `run-close`, `request`, `requests`, `approve`, `reject`, and `log`; `--help` lists them; `log` writes the DB row plus the JSONL line.
- [x] C4 An end-to-end orchestration test in a temporary git repo proves: run start → commit request → approve (real commit hash) → work log with the hash and `run_id` → run close `completed`; a rejected request leaves the tree unchanged.
- [x] C5 `/osp-workflow` (canonical + `.trae` copy) is rewritten in English: server status/start → sync → select 1–4 roles (load or create) → one sub-agent per role, sequentially → each subagent submits a commit request → main agent reviews and approves/rejects → work log → run close → stop the server only if the workflow started it; the requirement/docs/write-back phases remain.
- [x] C6 Tests are green: `uv run pytest` and `node --test` cover the new APIs and CLI helpers; the CLI help output is shown in the transcript.
- [x] C7 README, `docs/README.md`, TRD, `commands/roleloader.md`, `.osp/plan.md`, and the kanban row are synced; `python scripts/osp_init.py` runs after the new files.

## Write-back check

- [x] Architecture changed? → TRD run/commit endpoints and workflow flow updated.
- [x] Commands changed? → `commands/osp-workflow.md` + `.trae` copy and `commands/roleloader.md` updated.
- [x] Project structure changed? → `python scripts/osp_init.py`; kanban row to done.

## Out of scope

- Parallel sub-agents (roles run sequentially to avoid git interference).
- Automatic merges, pushes, or rebases.
- Docker packaging.
