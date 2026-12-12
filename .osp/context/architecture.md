# Project architecture (L0 structural analysis · 2026-12-06T20:00:11)

> Honest boundary: this graph is **directory-level file structure**; no dependency/import analysis was performed (L0). Each node's evidence is the entry list under its path. For an import-level graph, use the external TopoCodology CLI (`topo graph --root .`).

```mermaid
graph TD
  ROOT["old-school-programming"]
  ROOT --> _screenshots[".screenshots (1 items)"]
  ROOT --> _trae[".trae (5 items)"]
  ROOT --> docs["docs (10 items)"]
  ROOT --> evals["evals (4 items)"]
  ROOT --> roles["roles (11 items)"]
  ROOT --> rules["rules (1 items)"]
  ROOT --> scripts["scripts (21 items)"]
  ROOT --> skills["skills (58 items)"]
  ROOT --> templates["templates (10 items)"]
  ROOT --> tests["tests (31 items)"]
```

## Directory details (evidence inventory)

- Root files (6): .gitignore, README.md, package-lock.json, projects.json, pyproject.toml, uv.lock
- `.screenshots/` (1 entries): .tmp/
- `.trae/` (5 entries): documents/, hooks.json, hooks.json.bak-20261201220049, runtime-reinstall/, trae-sandbox-hardening/
- `docs/` (10 entries): README.md, adr/, handoff/, intent/, plans/, prd/, research/, sad/, specs/, trd/
- `evals/` (4 entries): README.md, cases/, run_evals.py, test_osp_board.py
- `roles/` (8 entries): algo-designer/, am/, architect/, builder/, engineer/, pm/, reviewer/, ui-designer/
- `rules/` (1 entries): osp-core.md
- `scripts/` (21 entries): __init__.py, osp_attention.py, osp_board.py, osp_bootstrap.py, osp_brief.py, osp_capabilities.py, osp_check.py, osp_cleanup.py, osp_commit_gate.py, osp_docs_index.py, osp_events.py, osp_hook.py…
- `skills/` (31 entries): old-school-programming/, osp-algorithm/, osp-architecture/, osp-arm/, osp-attention/, osp-board/, osp-bug/, osp-build/, osp-code-review/, osp-codebase-design/, osp-correct-course/, osp-decompose/, osp-doc/, osp-experiment/, osp-feature/, osp-init/, osp-integrated-acceptance/, osp-mvp/, osp-party-mode/, osp-pr/, osp-prd/, osp-problem-definition/, osp-refactor/, osp-retrospective/, osp-status/, osp-tdd/, osp-triage/, osp-watchdog/, osp-why/, osp-wizard/, serena/
- `templates/` (10 entries): adr/, archive/, context/, plan/, prd/, process/, sad/, spec/, trd/, trd-change.md
- `tests/` (31 entries): test_commit_gate.py, test_eval_runner.py, test_hook_errors.py, test_install.py, test_osp_architecture_lane.py, test_osp_attention.py, test_osp_board.py, test_osp_brief.py, test_osp_bug_route.py, test_osp_check.py, test_osp_cleanup.py, test_osp_docs_index.py…
