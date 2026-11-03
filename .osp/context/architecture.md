# Project architecture (L0 structural analysis · 2026-11-03T15:45:11)

> Honest boundary: this graph is **directory-level file structure**; no dependency/import analysis was performed (L0). Each node's evidence is the entry list under its path. Connect archex (L1; WSL on Windows) for an AST dependency graph.

```mermaid
graph TD
  ROOT["old-school-programming"]
  ROOT --> _screenshots[".screenshots (6 items)"]
  ROOT --> _trae[".trae (6 items)"]
  ROOT --> cli["cli (1 items)"]
  ROOT --> console["console (6 items)"]
  ROOT --> docs["docs (9 items)"]
  ROOT --> evals["evals (6 items)"]
  ROOT --> plugin["plugin (11 items)"]
  ROOT --> roles["roles (10 items)"]
  ROOT --> rules["rules (1 items)"]
  ROOT --> scripts["scripts (15 items)"]
  ROOT --> server["server (13 items)"]
  ROOT --> skills["skills (31 items)"]
  ROOT --> templates["templates (5 items)"]
  ROOT --> tests["tests (28 items)"]
```

## Directory details (evidence inventory)

- Root files (6): .gitignore, README.md, package-lock.json, projects.json, pyproject.toml, uv.lock
- `.screenshots/` (6 entries): .tmp/, m2-constellation.png, m2-logs-list.png, m2-modules.png, m2-roles.png, m4-board.png
- `.trae/` (6 entries): documents/, hooks.json, hooks.json.bak-20261101-115702, hooks.json.bak-20261101-125619, runtime-reinstall/, trae-sandbox-hardening/
- `cli/` (1 entries): osp.py
- `console/` (6 entries): build.mjs, index.html, package-lock.json, package.json, src/, tsconfig.json
- `docs/` (9 entries): README.md, adr/, handoff/, intent/, plans/, prd/, research/, specs/, trd/
- `evals/` (6 entries): README.md, cases/, run_evals.py, test_osp_board.py, test_osp_eval.py, test_osp_graph.py
- `plugin/` (11 entries): .claude-plugin/, .trae-plugin/, AGENTS.md, README.md, assets/, hooks/, roles/, rules/, scripts/, skills/, templates/
- `roles/` (10 entries): analyst/, architect/, builder/, dev/, engineer/, osp-analyst/, osp-architect/, pm/, reviewer/, ux-designer/
- `rules/` (1 entries): osp-core.md
- `scripts/` (15 entries): __init__.py, build_installer.py, osp_board.py, osp_bootstrap.py, osp_capabilities.py, osp_eval.py, osp_graph.py, osp_hook.py, osp_init.py, osp_install.py, osp_package.py, osp_setup.py…
- `server/` (13 entries): __init__.py, __main__.py, app.py, board.py, commits.py, config.py, db.py, hooks.py, modules.py, projects.py, roles.py, runs.py…
- `skills/` (31 entries): old-school-programming/, osp-advanced-elicitation/, osp-architecture/, osp-arm/, osp-board/, osp-bootstrap/, osp-brainstorming/, osp-build/, osp-code-review/, osp-correct-course/, osp-create-epics-and-stories/, osp-customize/…
- `templates/` (5 entries): adr.md, plan.md, prd/, spec.md, trd/
- `tests/` (28 entries): console.test.mjs, roleloader.test.mjs, test_activation.py, test_api_roles.py, test_board.py, test_build_installer.py, test_commit_requests_api.py, test_commits.py, test_console.py, test_db.py, test_eval_runner.py, test_hook_deploy.py…
