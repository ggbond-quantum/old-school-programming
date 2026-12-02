---
id: spec-2026-12-02-workflow-phase-1-file-contracts
type: spec
work_item: K37
status: satisfied
supersedes: null
owner: r-analyst
created: 2026-12-02
---

# Spec: Workflow Phase 1 — File Contracts and Migration

- Date: 2026-12-02
- Status: satisfied
- traces_to: TRD [05 State Layout and File Contracts](../trd/2026-12-02-super-agent-workflow/05-state-layout-and-file-contracts.md), [07 Rollout](../trd/2026-12-02-super-agent-workflow/07-metrics-rollout-and-out-of-scope.md)
- Tech refs: TRD 05 (file contracts); TRD 07 Phase 1

> Path correction (2026-12-02): role definitions live in `roles/`; `.osp/roles/`
> holds only the worklog and its lock.

## Background

Phase 0 froze the top-level design. Phase 1 makes the file contracts real **without changing workflow behavior**: role packages move under `roles/`, documents gain front-matter, the kanban gains `type` / `parked` / `primary_doc`, and the inbox, docs-index, and attention-ledger contracts become concrete. AM behavior, the attention protocol, and Orca dispatch stay out of scope.

## Scope

**In scope**

- Role path migration and legacy worklog merge.
- Document front-matter in templates, the Phase 0 TRD, and this Spec.
- Kanban schema upgrade and the one-time K1–K36 migration.
- Inbox / docs-index / attention-ledger schemas plus a deterministic index rebuild helper.
- Reference updates, `.gitignore`, and schema tests.

**Out of scope**

- Adding `am` / `algo-designer`, retiring `dev` / `osp-architect` (Phase 2).
- Attention protocol behavior, AM playbook, Orca dispatch, merge gate (Phase 2–3).
- Rewriting legacy documents or legacy worklog lines.
- Any server, database, console, or terminal CLI.

## Work breakdown

| # | Work | Concrete changes |
|---|---|---|
| 1 | Role layout | Role definitions live in `roles/<id>/` (`role.toml`, `SKILL.md`, `SOUL.md`); worklogs live in `.osp/roles/<id>/worklog.jsonl`; never rewrite legacy lines |
| 2 | Document front-matter | Add the block to all document templates (`spec`, `adr`, `plan`, and the PRD/TRD section templates); apply it to the 8 Phase 0 TRD chapters and this Spec; legacy documents unchanged |
| 3 | Kanban schema | `scripts/osp_board.py`: add `parked` to `STATUSES`; `COLUMNS` → `id/task/type/status/primary_doc/updated/note`; one-time K1–K36 migration (`type=legacy`, `primary_doc` from `spec`); update `tests/test_osp_board.py` |
| 4 | New file contracts | Document `.osp/inbox.jsonl`, `.osp/docs/index.jsonl`, `~/.osp/attention.jsonl`; add the `health` block to `state.md`, the metadata block to `plan.md`, and the `item` field to `commit-request.json` (validation deferred) |
| 5 | Rebuild helper | New stdlib-only `scripts/osp_docs_index.py` with `rebuild` and `check`; docs without front-matter are indexed as `legacy`; output is deterministic |
| 6 | References and packaging | Update 14 `skills/osp-*` files, `scripts/osp_package.py`, `scripts/osp_install.py`, `tests/test_install.py`, `tests/test_osp_package.py`, `tests/test_osp_routing.py`, `tests/test_osp_init.py`, `docs/README.md`, `README.md`, `.gitignore` |
| 7 | Verification | Schema fixtures, board migration test, reference scan, full pytest, behavior-neutral diff review |

## Acceptance criteria

- [x] Role definitions live in `roles/<id>/` (`role.toml`, `SKILL.md`, `SOUL.md`); `.osp/roles/<id>/worklog.jsonl` holds the ledger; `git ls-files 'roles/*'` is non-empty. Evidence: command output.
- [x] Legacy worklogs are preserved: the six existing `.osp/roles/<id>/worklog.jsonl` files have the same line counts and SHA-256 hashes as the pre-migration snapshot. Evidence: before/after hashes.
- [x] `.gitignore` tracks `roles/**` and `.osp/roles/**/worklog.jsonl`, ignores `.osp/roles/**/worklog.lock`; `git check-ignore` returns the lock file and not `role.toml`. Evidence: command output.
- [x] All document templates and the 8 Phase 0 TRD chapters carry front-matter with `id / type / work_item / status / supersedes / owner / created`; legacy documents are unchanged. Evidence: template diff + `git status docs/`.
- [x] The kanban header is `id | task | type | status | primary_doc | updated | note`; K1–K36 have `type=legacy` and their old `spec` value in `primary_doc`; the parser accepts `parked`. Evidence: board fixture test.
- [x] `python scripts/osp_docs_index.py rebuild` twice produces byte-identical `.osp/docs/index.jsonl`; docs without front-matter are indexed as `legacy`. Evidence: two rebuilds + diff.
- [x] Schema fixtures for inbox, docs index, and attention ledger validate; `state.md`, `plan.md`, and `commit-request.json` accept the new fields. Evidence: schema tests.
- [x] No source reference points at `.osp/roles/<id>/role.toml` (definitions) or root `roles/<id>/worklog.jsonl` (worklogs); a repo scan finds the corrected split. Evidence: reference-scan output.
- [x] The existing test suite passes: `uv run pytest -q` green. Evidence: test output.
- [x] No workflow behavior changes: `.osp/state.md` still reports OBSERVING; no dispatch or attention code is added. Evidence: state line + diff review.

## Evidence

- Role layout: `roles/` has 12 role directories with `role.toml` + `SKILL.md` (+ `SOUL.md`); `.osp/roles/` has 12 worklogs; `git ls-files 'roles/*'` is non-empty.
- Legacy worklogs: architect 7/`8393F732...`, b-analyst 1/`715BD589...`, builder 2/`0FC2C151...`, dev 13/`7A316BF1...`, engineer 60/`4A32D002...`, reviewer 19/`72679FB0...` — unchanged before/after.
- `.gitignore`: `git check-ignore` -> `.osp/roles/engineer/worklog.lock`; `role.toml` is not ignored.
- Front-matter: 12 templates + 8 TRD chapters + this Spec; `git status docs/` shows only intended changes.
- Kanban: `python scripts/osp_board.py migrate` -> 37 rows; K1–K36 `type=legacy`; K37 `feature/doing`.
- Docs index: two rebuilds -> identical SHA-256 `02AF7053...`; `check` -> OK (86 entries).
- Schema tests: `test_schema_contracts.py` + `test_osp_docs_index.py` -> 6 passed.
- Reference scan: 0 old root `roles/` references; 0 `.osp/.osp` double prefixes.
- Tests: `uv run pytest -q` -> 80 passed in 81.35s.
- State contract: `tests/test_state_contract.py` -> 1 passed; the hook preserves `Enforcement` and `Health` rows.
- Behavior: `.osp/state.md` Enforcement = OBSERVING; no dispatch or attention code added.

## Test plan

- `tests/test_osp_board.py`: new schema, `parked`, legacy board fixture, type-aware done gate (legacy keeps the old rule).
- `tests/test_osp_docs_index.py` (new): front-matter parsing, legacy fallback, deterministic rebuild, `check` detects drift.
- `tests/test_schema_contracts.py` (new): required fields for inbox / docs-index / attention lines; `commit-request.json` tolerates `item`.
- `tests/test_install.py`, `test_osp_package.py`, `test_osp_routing.py`, `test_osp_init.py`: path updates.
- Full run: `uv run pytest -q`.

## Migration safety

- Use `git mv` for tracked role files; no deletion.
- Snapshot legacy worklog hashes before the move; verify after.
- Do not rewrite legacy worklog lines or legacy documents.
- Keep an old-board fixture in the test; the one-time migration maps `spec` → `primary_doc` and adds `type=legacy`.
- On failure, `git mv` back and restore the kanban from Git.

## Commit split

1. `refactor(roles): move role packages under .osp/roles`
2. `feat(schema): define inbox, docs index, and attention ledger contracts`
3. `docs(templates): add front-matter to document templates`
4. `feat(board): add type, parked, and primary_doc`
5. `chore(paths): update role path references and gitignore`
6. `test(schema): add contract, rebuild, and migration tests`

## Risks

- Hidden `roles/` references in skills, installer, or tests → reference scan + full pytest.
- Windows path and lock behavior → schema tests run on the repo's Windows environment.
- Kanban rewrite losing legacy rows → old-board fixture + row-count check.
- YAML parsing without a dependency → restrict to the documented key/value block; fail loudly on malformed front-matter.

## Write-back check

- [x] New architectural decision made? → no ADR needed; the TRD is the design source
- [x] Conventions or architecture changed? → no TRD change; TRD 05 already requires front-matter for durable documents
- [x] Project structure changed? → refreshed the digest: `python scripts/osp_init.py` (107 files, 11 directories)
