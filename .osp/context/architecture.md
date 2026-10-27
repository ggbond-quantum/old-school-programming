# Project architecture (L0 structural analysis · 2026-10-27T21:32:06)

> Honest boundary: this graph is **directory-level file structure**; no dependency/import analysis was performed (L0). Each node's evidence is the entry list under its path. Connect archex (L1; WSL on Windows) for an AST dependency graph.

```mermaid
graph TD
  ROOT["old-school-programming"]
  ROOT --> _screenshots[".screenshots (1 items)"]
  ROOT --> _trae[".trae (8 items)"]
  ROOT --> commands["commands (11 items)"]
  ROOT --> docs["docs (8 items)"]
  ROOT --> evals["evals (6 items)"]
  ROOT --> roles["roles (10 items)"]
  ROOT --> rules["rules (1 items)"]
  ROOT --> scripts["scripts (8 items)"]
  ROOT --> server["server (8 items)"]
  ROOT --> skills["skills (20 items)"]
  ROOT --> templates["templates (5 items)"]
  ROOT --> tests["tests (8 items)"]
```

## Directory details (evidence inventory)

- Root files (4): .gitignore, README.md, pyproject.toml, uv.lock
- `.screenshots/` (1 entries): .tmp/
- `.trae/` (8 entries): commands/, documents/, hooks.json, roles/, rules/, scripts/, skills/, templates/
- `commands/` (11 entries): osp-arm.md, osp-board.md, osp-bootstrap.md, osp-doc.md, osp-eval.md, osp-graph.md, osp-init.md, osp-status.md, osp-why.md, osp-workflow.md, roleloader.md
- `docs/` (8 entries): README.md, adr/, intent/, plans/, prd/, research/, specs/, trd/
- `evals/` (6 entries): README.md, cases/, run_evals.py, test_osp_board.py, test_osp_eval.py, test_osp_graph.py
- `roles/` (10 entries): analyst/, architect/, builder/, dev/, engineer/, osp-analyst/, osp-architect/, pm/, reviewer/, ux-designer/
- `rules/` (1 entries): osp-core.md
- `scripts/` (8 entries): __init__.py, osp_board.py, osp_bootstrap.py, osp_eval.py, osp_graph.py, osp_hook.py, osp_init.py, roleloader.mjs
- `server/` (8 entries): __init__.py, __main__.py, app.py, commits.py, db.py, modules.py, roles.py, worklogs.py
- `skills/` (20 entries): old-school-programming/, osp-advanced-elicitation/, osp-architecture/, osp-brainstorming/, osp-build/, osp-code-review/, osp-correct-course/, osp-create-epics-and-stories/, osp-customize/, osp-deep-recon/, osp-help/, osp-party-mode/…
- `templates/` (5 entries): adr.md, plan.md, prd/, spec.md, trd/
- `tests/` (8 entries): roleloader.test.mjs, test_activation.py, test_api_roles.py, test_commits.py, test_db.py, test_modules.py, test_role_packages.py, test_worklogs.py
