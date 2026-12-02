# Project architecture (L0 structural analysis · 2026-12-02T19:35:51)

> Honest boundary: this graph is **directory-level file structure**; no dependency/import analysis was performed (L0). Each node's evidence is the entry list under its path. For an import-level graph, use the external TopoCodology CLI (`topo graph --root .`).

```mermaid
graph TD
  ROOT["old-school-programming"]
  ROOT --> _screenshots[".screenshots (6 items)"]
  ROOT --> _trae[".trae (5 items)"]
  ROOT --> docs["docs (9 items)"]
  ROOT --> evals["evals (4 items)"]
  ROOT --> plugin["plugin (11 items)"]
  ROOT --> roles["roles (12 items)"]
  ROOT --> rules["rules (1 items)"]
  ROOT --> scripts["scripts (15 items)"]
  ROOT --> skills["skills (35 items)"]
  ROOT --> templates["templates (7 items)"]
  ROOT --> tests["tests (17 items)"]
```

## Directory details (evidence inventory)

- Root files (6): .gitignore, README.md, package-lock.json, projects.json, pyproject.toml, uv.lock
- `.screenshots/` (6 entries): .tmp/, m2-constellation.png, m2-logs-list.png, m2-modules.png, m2-roles.png, m4-board.png
- `.trae/` (5 entries): documents/, hooks.json, hooks.json.bak-20261201220049, runtime-reinstall/, trae-sandbox-hardening/
- `docs/` (9 entries): README.md, adr/, handoff/, intent/, plans/, prd/, research/, specs/, trd/
- `evals/` (4 entries): README.md, cases/, run_evals.py, test_osp_board.py
- `plugin/` (11 entries): .claude-plugin/, .trae-plugin/, AGENTS.md, README.md, assets/, hooks/, roles/, rules/, scripts/, skills/, templates/
- `roles/` (12 entries): algo-designer/, am/, architect/, b-analyst/, builder/, dev/, engineer/, osp-architect/, pm/, r-analyst/, reviewer/, ux-designer/
- `rules/` (1 entries): osp-core.md
- `scripts/` (15 entries): __init__.py, osp_attention.py, osp_board.py, osp_bootstrap.py, osp_brief.py, osp_capabilities.py, osp_commit_gate.py, osp_docs_index.py, osp_events.py, osp_hook.py, osp_init.py, osp_install.py…
- `skills/` (35 entries): old-school-programming/, osp-advanced-elicitation/, osp-algorithm/, osp-architecture/, osp-arm/, osp-attention/, osp-board/, osp-bootstrap/, osp-brainstorming/, osp-build/, osp-code-review/, osp-correct-course/…
- `templates/` (7 entries): adr.md, algorithm-note.md, experiment-spec.md, plan.md, prd/, spec.md, trd/
- `tests/` (17 entries): test_commit_gate.py, test_eval_runner.py, test_hook_errors.py, test_install.py, test_osp_attention.py, test_osp_board.py, test_osp_brief.py, test_osp_docs_index.py, test_osp_events.py, test_osp_init.py, test_osp_merge_gate.py, test_osp_package.py…
