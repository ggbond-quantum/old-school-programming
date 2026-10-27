# Plan: Role system M3 — workflow dispatch and commit gate

- Date: 2026-10-27
- Status: completed
- Related: Spec docs/specs/2026-10-27-role-system-m3.md; PRD docs/prd/2026-10-27-role-management-system/ (F11); TRD docs/trd/2026-10-27-role-management-system/; ADR docs/adr/2026-10-27-role-system-database-and-server.md

## Goal

Make `/osp-workflow` orchestrate roles end to end: start the server, load or create roles, dispatch one sub-agent per role, gate each commit, record a work log, close the run, and stop the server when the workflow started it.

## Scope

- In: `server/runs.py`, run routes, commit request list/detail routes, `roleloader` orchestration verbs, an end-to-end orchestration test, the `/osp-workflow` and `/roleloader` command docs, README/TRD updates.
- Out: parallel role execution, git push/merge/rebase, Docker, console changes.

## Steps (small, runnable, verified)

1. **Pre-register:** create this Plan and the M3 Spec; set kanban K5 to `doing` with the Spec path; rewrite `.osp/plan.md` with the M3 criteria.
2. **Runs API:** write failing tests for create/list/close and unknown roles/runs; add `server/runs.py` and the routes. Evidence: pytest green.
3. **Commit request list/detail:** write failing tests for status/role filters and 404; add the routes. Evidence: pytest green.
4. **CLI verbs:** add `run-start`, `run-close`, `request`, `requests`, `approve`, `reject`, `log`; extend `--help`; test the pure helpers. Evidence: `node --test` green; help output.
5. **Orchestration test:** simulate a sub-agent in a temp git repo through the API: run → request → approve → log → close, plus a rejected path. Evidence: pytest green; real commit hash stored.
6. **Workflow rewrite:** replace the single-agent build stage with the server → roles → dispatch → gate → log → stop flow, in English; keep the docs and write-back phases.
7. **Verification:** `uv run pytest`, `node --test`, `roleloader --help`, a real CLI smoke against a temporary root if feasible.
8. **Write-back:** README/TRD/commands/plan/kanban sync, `osp_init.py`, check every criterion, commit by module.

## Three essentials per step

Each step reports: (1) what the step does, (2) what the new code does, (3) what a successful run shows.

## Evidence

- pytest 42 passed (new run, request-list, and orchestration tests); node tests 13 passed (including CLI help and helpers).
- CLI smoke on port 6678 against a temporary git repo: run 1 → pending request 1 → approved commit `7813d5b7…` → work log with the same hash → run `completed`; `.osp/roles/dev/worklog.jsonl` present.
- `node scripts/roleloader.mjs --help` lists `run-start`, `run-close`, `request`, `requests`, `approve`, `reject`, `log`.
- `/osp-workflow` and `/roleloader` command docs rewritten; `.trae` copies refreshed.

## Risks

- A sub-agent commits unrelated files → the commit gate only stages the listed files and rejects a changed tree.
- Role count explosion → cap the cast at four roles and confirm it in one line.
- Server already running → reuse it and do not stop it at the end.
- Failure mid-chain → close the run as `failed`/`blocked`, write no work log, and do not approve pending requests.
