# Project architecture (L0 structural analysis · 2026-12-05T11:32:05)

> Honest boundary: this graph is **directory-level file structure**; no dependency/import analysis was performed (L0). Each node's evidence is the entry list under its path. For an import-level graph, use the external TopoCodology CLI (`topo graph --root .`).

```mermaid
graph TD
  ROOT["old-school-programming"]
  ROOT --> _screenshots[".screenshots (1 items)"]
  ROOT --> _trae[".trae (5 items)"]
  ROOT --> docs["docs (10 items)"]
  ROOT --> evals["evals (4 items)"]
  ROOT --> plugin["plugin (11 items)"]
  ROOT --> roles["roles (12 items)"]
  ROOT --> rules["rules (1 items)"]
  ROOT --> scripts["scripts (19 items)"]
  ROOT --> skills["skills (56 items)"]
  ROOT --> templates["templates (13 items)"]
  ROOT --> tests["tests (27 items)"]
```

## Directory details (evidence inventory)

- Root files (6): .gitignore, README.md, package-lock.json, projects.json, pyproject.toml, uv.lock
- `.screenshots/` (1 entries): .tmp/
- `.trae/` (5 entries): documents/, hooks.json, hooks.json.bak-20261201220049, runtime-reinstall/, trae-sandbox-hardening/
- `docs/` (10 entries): README.md, adr/, handoff/, intent/, plans/, prd/, research/, sad/, specs/, trd/
- `evals/` (4 entries): README.md, cases/, run_evals.py, test_osp_board.py
- `plugin/` (11 entries): .claude-plugin/, .trae-plugin/, AGENTS.md, README.md, assets/, hooks/, roles/, rules/, scripts/, skills/, templates/
- `roles/` (12 entries): algo-designer/, am/, architect/, b-analyst/, builder/, dev/, engineer/, osp-architect/, pm/, r-analyst/, reviewer/, ux-designer/
- `rules/` (1 entries): osp-core.md
- `scripts/` (19 entries): __init__.py, osp_attention.py, osp_board.py, osp_bootstrap.py, osp_brief.py, osp_capabilities.py, osp_cleanup.py, osp_commit_gate.py, osp_docs_index.py, osp_events.py, osp_hook.py, osp_init.py…
- `skills/` (56 entries): old-school-programming/, osp-advanced-elicitation/, osp-algorithm/, osp-architecture/, osp-architecture-design/, osp-architecture-scan/, osp-arm/, osp-attention/, osp-baseline/, osp-board/, osp-bootstrap/, osp-brainstorming/…
- `templates/` (13 entries): adr.md, algorithm-note.md, archive/, bug-spec.md, context.md, experiment-spec.md, minutes.md, plan.md, prd/, refactor-spec.md, sad/, spec.md…
- `tests/` (27 entries): test_commit_gate.py, test_eval_runner.py, test_hook_errors.py, test_install.py, test_osp_architecture_lane.py, test_osp_attention.py, test_osp_board.py, test_osp_brief.py, test_osp_bug_route.py, test_osp_cleanup.py, test_osp_docs_index.py, test_osp_events.py…
