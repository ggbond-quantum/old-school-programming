# Plan: OSP necessity vs Trae native capabilities

- Date: 2026-10-29
- Status: done
- Related: docs/specs/2026-10-29-osp-necessity-vs-trae.md

## Goal

Decide, with cited evidence, which parts of OSP are still necessary now that Trae ships competing native features, and which parts should be merged or dropped.

## Scope

- In: 13 OSP capability groups; Trae official docs; repo evidence; Keep/Merge/Drop per group; overall necessity rating for the project author.
- Out: implementing the recommendations; competitor deep-dives; pricing/market analysis.

## Capability groups (matrix rows)

1. Stepwise coding protocol (`skills/old-school-programming/SKILL.md`, `.trae/rules/osp-core.md`)
2. Boundary enforcement (`scripts/osp_hook.py`, `.osp/contract.json`, `.osp/ledger.jsonl`)
3. Document pipeline (`templates/`, `skills/osp-doc`, `docs/prd|trd|specs|plans|adr`)
4. Workflow orchestration (`skills/osp-workflow`, `roles/`)
5. Role packages + role server (`roles/<id>/`, `server/`, `.osp/roles.db`)
6. Commit gate (`server/commits.py`, `roleloader request|approve|reject`)
7. Evidence gate + kanban (`scripts/osp_board.py`, `.osp/kanban.md`, Stop hook)
8. Bootstrap contract (`scripts/osp_bootstrap.py`)
9. Import graph + module eval (`scripts/osp_graph.py`, `scripts/osp_eval.py`)
10. Console (`console/`)
11. Machine runtime + installer + CLI (`scripts/osp_install.py`, `scripts/osp_setup*.py`, `cli/`)
12. Multi-host plugin package (`scripts/osp_package.py`, `.trae-plugin`, `.claude-plugin`, `AGENTS.md`)
13. Ported workflow skills library (`skills/osp-*`)

## Steps

1. Inventory OSP groups from the repo — evidence: paths above.
2. Inventory Trae features from official docs — evidence: docs.trae.cn URLs.
3. Fill the matrix with Keep/Merge/Drop, one reason each.
4. Write the report and verdict, including counter-arguments.
5. Reviewer re-checks ≥3 URLs and every repo path; fixes broken citations.
6. Write-back: trigger the Spec and checklist; commit the Plan/Spec; move the board row.

## Completion criteria

- [x] The Spec's C1–C5 all pass with recorded evidence

## Revision 1 — author feedback (2026-10-29)

Steps:

7. Re-read the report against the author's three objections (docs location, forced dispatch, role ledger/module views) — evidence: the revised sections 1–9.
8. Adjust the matrix and verdict to two audiences — evidence: 13 rows, Keep 7 / Merge 4 / optional 2 / Drop 1.
9. Record the scope decision as an ADR — evidence: `docs/adr/2026-10-29-osp-scope-after-trae-review.md`.

Completion criteria:

- [x] The Spec's R1–R6 all pass with recorded evidence.

## Risks

- Trae docs can change → cite the fetched page and date, not memory.
- The report could flatter the project → require a counter-argument section and a "what would make OSP unnecessary" test.
- Scope creep into a remake plan → recommendations stay at Keep/Merge/Drop, no implementation.

## Refs

- Spec: docs/specs/2026-10-29-osp-necessity-vs-trae.md
- Report: docs/research/2026-10-29-osp-necessity-vs-trae.md (gitignored)

## Evidence

- Report: `docs/research/2026-10-29-osp-necessity-vs-trae.md` (gitignored; 13-row comparison matrix; verdict 有条件必要)
- Docs fetched 2026-10-29:
  - https://docs.trae.cn/ide_trae-overview?lang=zh
  - https://docs.trae.cn/ide_skills?lang=zh
  - https://docs.trae.cn/ide_rules?lang=zh
  - https://docs.trae.cn/ide_memories?lang=zh
  - https://docs.trae.cn/ide_automate-actions-with-hooks?lang=zh
  - https://docs.trae.cn/ide_agent?lang=zh
  - https://docs.trae.cn/ide_built-in-agent?lang=zh
  - https://docs.trae.cn/ide_subagents?lang=zh
  - https://docs.trae.cn/ide_built-in-workflows?lang=zh
  - https://docs.trae.cn/ide_agent-powered-code-review?lang=zh
  - https://docs.trae.cn/ide_codebase-indexing?lang=zh
  - https://docs.trae.cn/ide_number-sign?lang=zh
  - https://docs.trae.cn/ide_slash-commands?lang=zh
  - https://docs.trae.cn/cli_what-is-trae-cli?lang=zh — 404 `[unverified]`
  - https://docs.trae.cn/cli_basic-usage?lang=zh — CLI fallback (verified)
  - https://docs.trae.cn/ide_model-context-protocol?lang=zh
- Repo paths read: `README.md`, `docs/README.md`, `rules/osp-core.md`, `.trae/hooks.json`, `.osp/contract.json`, `docs/specs/2026-10-29-osp-necessity-vs-trae.md`, `skills/old-school-programming|osp-workflow|osp-doc|osp-build|osp-code-review`, `roles/analyst/role.toml`, `scripts/osp_hook.py|osp_board.py|osp_bootstrap.py|osp_graph.py|osp_eval.py|osp_install.py`, `server/commits.py`, `plugin/.trae-plugin/plugin.json`, `plugin/.claude-plugin/plugin.json`, `plugin/AGENTS.md`, `docs/adr/2026-10-29-plugin-package-multi-agent.md`, plus directory inventories of `skills/`, `roles/`, `server/`, `console/`, `cli/`, `tests/`, `evals/`.
- Revision 1 verification (reviewer, 2026-10-29):
  - Re-fetched `https://docs.trae.cn/ide_built-in-workflows?lang=zh` (Plan → `.trae/documents/`; Spec → `.trae/specs/<task>/` with `spec.md`, `tasks.md`, `checklist.md`) and `https://docs.trae.cn/ide_subagents?lang=zh` (Markdown subagents, independent context, does not pollute the main Agent history).
  - Paths confirmed: `.gitignore:33` = `.trae/`; `docs/README.md` doc map; `server/worklogs.py:23-25` writes `.osp/roles/<id>/worklog.jsonl`; `console/src/views/modules.ts` module view; `scripts/osp_eval.py:3-9` MQ/TurboMQ/MoJoFM; `skills/osp-workflow/SKILL.md:46-60` one sub-agent per role.
  - Matrix: 13 rows; Keep 7 (1, 3, 4, 5, 6, 7, 12) / Merge 4 (2, 8, 11, 13) / Keep-optional 2 (9, 10) / Drop 1 (10 remainder); rows 3, 4, 5 hybrids. Counts 31 skills dirs (29 `osp-*`), 20 tests, 5 evals match.
  - Citation fix: `server/worklogs.py:20-23` → `:23-25` (three occurrences), plus explicit paths added to the author-feedback block.
