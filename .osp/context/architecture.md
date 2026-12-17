# Project architecture (L0 structural analysis · 2026-12-17T11:05:47)

> Honest boundary: this graph is **directory-level file structure**; no dependency/import analysis was performed (L0). Each node's evidence is the entry list under its path. For an import-level graph, use the external TopoCodology CLI (`topo graph --root .`).

```mermaid
graph TD
  ROOT["old-school-programming"]
  ROOT --> _agents[".agents (1 items)"]
  ROOT --> _claude_plugin[".claude-plugin (2 items)"]
  ROOT --> _codebuddy_plugin[".codebuddy-plugin (1 items)"]
  ROOT --> _codex_plugin[".codex-plugin (1 items)"]
  ROOT --> _cursor_plugin[".cursor-plugin (1 items)"]
  ROOT --> _dsh[".dsh (1 items)"]
  ROOT --> _factory_plugin[".factory-plugin (1 items)"]
  ROOT --> _hermes_plugin[".hermes-plugin (1 items)"]
  ROOT --> _kimi_plugin[".kimi-plugin (1 items)"]
  ROOT --> _opencode[".opencode (4 items)"]
  ROOT --> _screenshots[".screenshots (1 items)"]
  ROOT --> _trae[".trae (5 items)"]
  ROOT --> _trae_plugin[".trae-plugin (1 items)"]
  ROOT --> docs["docs (11 items)"]
  ROOT --> evals["evals (4 items)"]
  ROOT --> hooks["hooks (1 items)"]
  ROOT --> roles["roles (8 items)"]
  ROOT --> rules["rules (1 items)"]
  ROOT --> scripts["scripts (23 items)"]
  ROOT --> skills["skills (38 items)"]
  ROOT --> templates["templates (9 items)"]
  ROOT --> tests["tests (51 items)"]
```

## Directory details (evidence inventory)

- Root files (8): .gitignore, README.md, gemini-extension.json, plugin.json, projects.json, pyproject.toml, qwen-extension.json, uv.lock
- `.agents/` (1 entries): plugins/
- `.claude-plugin/` (2 entries): marketplace.json, plugin.json
- `.codebuddy-plugin/` (1 entries): marketplace.json
- `.codex-plugin/` (1 entries): plugin.json
- `.cursor-plugin/` (1 entries): plugin.json
- `.dsh/` (1 entries): INSTALL.md
- `.factory-plugin/` (1 entries): plugin.json
- `.hermes-plugin/` (1 entries): plugin.yaml
- `.kimi-plugin/` (1 entries): plugin.json
- `.opencode/` (4 entries): .gitignore, INSTALL.md, package-lock.json, package.json
- `.screenshots/` (1 entries): .tmp/
- `.trae/` (5 entries): documents/, hooks.json, rules/, runtime-reinstall/, trae-sandbox-hardening/
- `.trae-plugin/` (1 entries): plugin.json
- `docs/` (11 entries): CONTEXT.md, README.md, adr/, handoff/, intent/, plans/, prd/, research/, sad/, specs/, trd/
- `evals/` (4 entries): README.md, cases/, run_evals.py, test_osp_board.py
- `hooks/` (1 entries): hooks.json
- `roles/` (8 entries): algo-designer/, am/, architect/, builder/, engineer/, pm/, reviewer/, ui-designer/
- `rules/` (1 entries): osp-core.md
- `scripts/` (23 entries): __init__.py, osp_attention.py, osp_board.py, osp_brief.py, osp_capabilities.py, osp_check.py, osp_cleanup.py, osp_commit_gate.py, osp_dispatch_check.py, osp_docs_index.py, osp_events.py, osp_hook.py…
- `skills/` (38 entries): osp-adr/, osp-algorithm/, osp-architecture/, osp-architecture-design/, osp-arm/, osp-attention/, osp-board/, osp-bug/, osp-bug-framing/, osp-build/, osp-code-review/, osp-codebase-design/…
- `templates/` (9 entries): adr/, archive/, context/, prd/, process/, sad/, spec/, trd/, trd-change.md
- `tests/` (51 entries): test_commit_gate.py, test_eval_runner.py, test_hook_errors.py, test_host_manifests.py, test_install.py, test_install_migration.py, test_install_scopes.py, test_osp_agent_scan.py, test_osp_architecture_lane.py, test_osp_attention.py, test_osp_board.py, test_osp_brief.py…
