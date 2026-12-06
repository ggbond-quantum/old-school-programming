# Spec: Native capability routing — preserve Trae skills, plugins, and MCP

- Date: 2026-10-30
- Status: satisfied
- traces_to: none — T-medium
- Tech refs: TRD docs/trd/archive/2026-10-22-osp/

## Background

OSP currently governs the development process but does not make Trae's native capabilities visible to the workflow or to role subagents. A broad OSP trigger description can crowd out domain skills (Zotero, NVIDIA, browser, deployment), and a role can start work without checking whether the tools it needs exist. This change adds a generated capability handoff table, preflight checks, routing rules, and static adoption evals so OSP governs process without swallowing native capability.

## Acceptance criteria

- [x] C1 `scripts/osp_capabilities.py` scans project skills (`.trae/skills`, `.agents/skills`), user skills (`~/.trae-cn/skills`), builtin skills (`~/.trae-cn/builtin_skills`), plugin skills (`~/.trae-cn/plugins/**/skills`), installed plugins (`installed-plugins.json` + `plugin-config.json` + manifests), MCP servers (`~/.trae-cn/mcps/**/mcp_*/SERVER_METADATA.json` + `.trae/mcp.json` + plugin `mcpServers`), and common CLIs; it writes `.osp/capabilities.md` with a capability-domain handoff table, per-source counts, missing domains, scan scope, and an honest boundary. It degrades to a partial table without crashing and never uses the network.
- [x] C2 `python scripts/osp_init.py` runs the scan and writes `.osp/capabilities.md`; the `osp-init` skill reports the table path, counts, and missing domains.
- [x] C3 `skills/osp-workflow/SKILL.md` adds a routing step after intent confirmation and before role dispatch: read the capability table, map the task to domains, build required vs optional lists, block before dispatching if a required capability is missing, and include the lists plus the preflight instruction in every dispatch prompt.
- [x] C4 Every `roles/*/SKILL.md` carries a `## Preflight (required)` section: read `.osp/capabilities.md`, verify required capabilities, return `BLOCKED: missing <capability>` and stop if any required item is absent, note optional gaps, and run the grill check “if this task is not OSP-owned, who should it be handed to?”; an unanswerable check returns `ROUTING_GAP` and stops.
- [x] C5 The domain-overlapping skills (`osp-deep-recon`, `osp-code-review`, `osp-ux`, `osp-qa-generate-e2e-tests`, `osp-architecture`, `osp-prd`, `osp-product-brief`, `osp-brainstorming`) each carry a `## Handoff` section naming at least one external capability (skill, plugin, or MCP), and their descriptions say what they are not for.
- [x] C6 `tests/test_osp_routing.py` asserts the seeded capability domains appear in the table, the eight skills carry Handoff sections, `osp-workflow` carries the routing step, every role carries Preflight + ROUTING_GAP, and prints static coverage as `N/N domains` (no percentages). `evals/README.md` adds a manual three-arm external-tool adoption test.
- [x] C7 `uv run pytest -q` and `node --test` are green; `python scripts/osp_init.py` writes the table; `python scripts/osp_package.py --install` rebuilds and reinstalls the plugin; the changed skills/scripts/roles are synced into `.trae/`.

## Write-back check

- [x] New decision? → ADR `docs/adr/2026-10-30-native-capability-routing.md`
- [x] Architecture/conventions changed? → TRD architecture/conventions
- [x] Structure changed? → `python scripts/osp_init.py`
- [x] Close-out? → commit the Spec/Plan/ADR/TRD/context/kanban; move K14 to `done`; check `.osp/plan.md`

## Out of scope

- Live transcript-based adoption scoring (the manual three-arm test is documented instead).
- Per-role `[requires]` tables in `role.toml` (the task-required list comes from the workflow).
- Automatic installation of missing tools.
- Scanning remote marketplace skills that are not installed.
