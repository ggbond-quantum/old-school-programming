# Project architecture (L0 structural analysis · 2026-10-28T12:14:33)

> Honest boundary: this graph is **directory-level file structure**; no dependency/import analysis was performed (L0). Each node's evidence is the entry list under its path. Connect archex (L1; WSL on Windows) for an AST dependency graph.

```mermaid
graph TD
  ROOT["old-school-programming"]
  ROOT --> _screenshots[".screenshots (6 items)"]
  ROOT --> _trae[".trae (8 items)"]
  ROOT --> cli["cli (1 items)"]
  ROOT --> commands["commands (11 items)"]
  ROOT --> console["console (6 items)"]
  ROOT --> docs["docs (8 items)"]
  ROOT --> evals["evals (6 items)"]
  ROOT --> roles["roles (10 items)"]
  ROOT --> rules["rules (1 items)"]
  ROOT --> scripts["scripts (12 items)"]
  ROOT --> server["server (12 items)"]
  ROOT --> skills["skills (20 items)"]
  ROOT --> templates["templates (5 items)"]
  ROOT --> tests["tests (19 items)"]
```

## Directory details (evidence inventory)

- Root files (4): .gitignore, README.md, pyproject.toml, uv.lock
- `.screenshots/` (6 entries): .tmp/, m2-constellation.png, m2-logs-list.png, m2-modules.png, m2-roles.png, m4-board.png
- `.trae/` (8 entries): commands/, documents/, hooks.json, roles/, rules/, scripts/, skills/, templates/
- `cli/` (1 entries): osp.py
- `commands/` (11 entries): osp-arm.md, osp-board.md, osp-bootstrap.md, osp-doc.md, osp-eval.md, osp-graph.md, osp-init.md, osp-status.md, osp-why.md, osp-workflow.md, roleloader.md
- `console/` (6 entries): build.mjs, index.html, package-lock.json, package.json, src/, tsconfig.json
- `docs/` (8 entries): README.md, adr/, intent/, plans/, prd/, research/, specs/, trd/
- `evals/` (6 entries): README.md, cases/, run_evals.py, test_osp_board.py, test_osp_eval.py, test_osp_graph.py
- `roles/` (10 entries): analyst/, architect/, builder/, dev/, engineer/, osp-analyst/, osp-architect/, pm/, reviewer/, ux-designer/
- `rules/` (1 entries): osp-core.md
- `scripts/` (12 entries): __init__.py, build_installer.py, osp_board.py, osp_bootstrap.py, osp_eval.py, osp_graph.py, osp_hook.py, osp_init.py, osp_install.py, osp_setup.py, osp_setup_gui.py, roleloader.mjs
- `server/` (12 entries): __init__.py, __main__.py, app.py, board.py, commits.py, config.py, db.py, modules.py, projects.py, roles.py, runs.py, worklogs.py
- `skills/` (20 entries): old-school-programming/, osp-advanced-elicitation/, osp-architecture/, osp-brainstorming/, osp-build/, osp-code-review/, osp-correct-course/, osp-create-epics-and-stories/, osp-customize/, osp-deep-recon/, osp-help/, osp-party-mode/…
- `templates/` (5 entries): adr.md, plan.md, prd/, spec.md, trd/
- `tests/` (19 entries): console.test.mjs, roleloader.test.mjs, test_activation.py, test_api_roles.py, test_board.py, test_build_installer.py, test_commit_requests_api.py, test_commits.py, test_console.py, test_db.py, test_install.py, test_modules.py…
