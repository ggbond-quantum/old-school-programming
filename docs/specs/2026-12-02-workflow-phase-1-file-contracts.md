---
id: spec-2026-12-02-workflow-phase-1-file-contracts
type: spec
work_item: K37
status: draft
supersedes: null
owner: r-analyst
created: 2026-12-02
---

# Spec: Workflow Phase 1 — File Contracts and Migration

- Date: 2026-12-02
- Status: draft
- traces_to: TRD [05 State Layout and File Contracts](../trd/2026-12-02-super-agent-workflow/05-state-layout-and-file-contracts.md), [07 Rollout](../trd/2026-12-02-super-agent-workflow/07-metrics-rollout-and-out-of-scope.md)
- Tech refs: TRD 05 (file contracts); TRD 07 Phase 1

## Background

Phase 0 froze the top-level design. Phase 1 makes the file contracts real **without changing workflow behavior**: role packages move under `.osp/roles/`, documents gain front-matter, the kanban gains `type` / `parked` / `primary_doc`, and the inbox, docs-index, and attention-ledger contracts become concrete. AM behavior, the attention protocol, and Orca dispatch stay out of scope.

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
| 1 | Role path migration | `git mv roles/<id>/{role.toml,SKILL.md,SOUL.md}` → `.osp/roles/<id>/`; merge with the 6 existing legacy worklog directories; create an empty `worklog.jsonl` where missing; never rewrite legacy lines |
| 2 | Document front-matter | Add the block to all document templates (`spec`, `adr`, `plan`, and the PRD/TRD section templates); apply it to the 8 Phase 0 TRD chapters and this Spec; legacy documents unchanged |
| 3 | Kanban schema | `scripts/osp_board.py`: add `parked` to `STATUSES`; `COLUMNS` → `id/task/type/status/primary_doc/updated/note`; one-time K1–K36 migration (`type=legacy`, `primary_doc` from `spec`); update `tests/test_osp_board.py` |
| 4 | New file contracts | Document `.osp/inbox.jsonl`, `.osp/docs/index.jsonl`, `~/.osp/attention.jsonl`; add the `health` block to `state.md`, the metadata block to `plan.md`, and the `item` field to `commit-request.json` (validation deferred) |
| 5 | Rebuild helper | New stdlib-only `scripts/osp_docs_index.py` with `rebuild` and `check`; docs without front-matter are indexed as `legacy`; output is deterministic |
| 6 | References and packaging | Update 14 `skills/osp-*` files, `scripts/osp_package.py`, `scripts/osp_install.py`, `tests/test_install.py`, `tests/test_osp_package.py`, `tests/test_osp_routing.py`, `tests/test_osp_init.py`, `docs/README.md`, `README.md`, `.gitignore` |
| 7 | Verification | Schema fixtures, board migration test, reference scan, full pytest, behavior-neutral diff review |

## Acceptance criteria

- [ ] Role packages live under `.osp/roles/<id>/`; `git ls-files 'roles/*'` is empty; `.osp/roles/` contains the 10 existing role directories, each with `role.toml`, `SKILL.md`, and `worklog.jsonl`. Evidence: command output.
- [ ] Legacy worklogs are preserved: the six existing `.osp/roles/<id>/worklog.jsonl` files have the same line counts and SHA-256 hashes as the pre-migration snapshot. Evidence: before/after hashes.
- [ ] `.gitignore` tracks `.osp/roles/**` and ignores `.osp/roles/**/worklog.lock`; `git check-ignore` returns the lock file and not `role.toml`. Evidence: command output.
- [ ] All document templates and the 8 Phase 0 TRD chapters carry front-matter with `id / type / work_item / status / supersedes / owner / created`; legacy documents are unchanged. Evidence: template diff + `git status docs/`.
- [ ] The kanban header is `id | task | type | status | primary_doc | updated | note`; K1–K36 have `type=legacy` and their old `spec` value in `primary_doc`; the parser accepts `parked`. Evidence: board fixture test.
- [ ] `python scripts/osp_docs_index.py rebuild` twice produces byte-identical `.osp/docs/index.jsonl`; docs without front-matter are indexed as `legacy`. Evidence: two rebuilds + diff.
- [ ] Schema fixtures for inbox, docs index, and attention ledger validate; `state.md`, `plan.md`, and `commit-request.json` accept the new fields. Evidence: schema tests.
- [ ] No source reference points at the old root `roles/`; a repo scan finds only `.osp/roles/` or explicit migration notes. Evidence: reference-scan output.
- [ ] The existing test suite passes: `uv run pytest -q` green. Evidence: test output.
- [ ] No workflow behavior changes: `.osp/state.md` still reports OBSERVING; no dispatch or attention code is added. Evidence: state line + diff review.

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

- [ ] New architectural decision made? → write an ADR (none expected; the TRD is the design source)
- [ ] Conventions or architecture changed? → update TRD 05 if a contract changes during implementation
- [ ] Project structure changed? → refresh the digest: `python scripts/osp_init.py`
