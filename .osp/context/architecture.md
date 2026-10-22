# Project architecture (L0 structural analysis · 2026-10-22T23:11:57)

> Honest boundary: this graph is **directory-level file structure**; no dependency/import analysis was performed (L0). Each node's evidence is the entry list under its path. Connect archex (L1; WSL on Windows) for an AST dependency graph.

```mermaid
graph TD
  ROOT["old-school-programming"]
  ROOT --> _trae[".trae (5 items)"]
  ROOT --> commands["commands (7 items)"]
  ROOT --> docs["docs (8 items)"]
  ROOT --> evals["evals (3 items)"]
  ROOT --> roles["roles (4 items)"]
  ROOT --> rules["rules (1 items)"]
  ROOT --> scripts["scripts (3 items)"]
  ROOT --> skills["skills (1 items)"]
  ROOT --> templates["templates (5 items)"]
```

## Directory details (evidence inventory)

- Root files (2): .gitignore, README.md
- `.trae/` (5 entries): commands/, documents/, hooks.json, rules/, skills/
- `commands/` (7 entries): osp-arm.md, osp-bootstrap.md, osp-doc.md, osp-init.md, osp-status.md, osp-why.md, osp-workflow.md
- `docs/` (8 entries): README.md, adr/, intent/, plans/, prd/, research/, specs/, trd/
- `evals/` (3 entries): README.md, cases/, run_evals.py
- `roles/` (4 entries): analyst.md, architect.md, engineer.md, reviewer.md
- `rules/` (1 entries): osp-core.md
- `scripts/` (3 entries): osp_bootstrap.py, osp_hook.py, osp_init.py
- `skills/` (1 entries): old-school-programming/
- `templates/` (5 entries): adr.md, plan.md, prd/, spec.md, trd/
