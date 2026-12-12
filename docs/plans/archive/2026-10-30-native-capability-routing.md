# Plan: Native capability routing

- Date: 2026-10-30
- Status: done
- Related: docs/specs/2026-10-30-native-capability-routing.md

## Goal

Keep OSP as the process layer while making Trae's native skills, plugins, MCP servers, and CLIs visible, routable, and preflight-checked, so no role silently starts without the tools it needs.

## Scope

- In: capability scan + `.osp/capabilities.md`, init integration, workflow routing, role preflight/grill check, handoff sections on eight skills, static routing eval, manual three-arm adoption test, docs, plugin rebuild.
- Out: live transcript scoring, per-role `requires` TOML, automatic tool installation, remote marketplace inventory.

## Steps

1. Add `scripts/osp_capabilities.py` with scan/render/write and a degraded-mode fallback; write `tests/test_osp_routing.py` first (red), then implement — evidence: scan fixture + generated table.
2. Call the scan from `scripts/osp_init.py`; update `skills/osp-init/SKILL.md` to report the table — evidence: init output + file exists.
3. Add the routing step to `skills/osp-workflow/SKILL.md` — evidence: required/optional lists in the skill text.
4. Add `## Preflight (required)` + `ROUTING_GAP` to all 10 role SKILL.md files — evidence: grep count 10/10.
5. Add `## Handoff` sections and “not for” description lines to the eight domain-overlapping skills — evidence: grep count 8/8.
6. Add the static routing assertions and the manual three-arm adoption section — evidence: test output `N/N domains`.
7. Update README, docs/README, TRD architecture/conventions, and ADR — evidence: paths.
8. Rebuild/reinstall the plugin and sync `.trae/` — evidence: package summary + copied files.
9. Run `uv run pytest -q`, `node --test`, and `python scripts/osp_init.py` — evidence: green output.

## Completion criteria

- [x] The Spec's C1–C7 all pass with recorded evidence.

## Risks

- MCP discovery is session-cache based → mark the source path and availability caveat; never claim a server is guaranteed.
- Scanning all plugin skills may be slow/large → keep the md to domains + counts, not a full inventory.
- Preflight can become a false blocker → only required items block; optional gaps are reported.
- Routing rules could themselves add context → keep them in the workflow/role cards, not in every skill.

## Refs

- Spec: docs/specs/2026-10-30-native-capability-routing.md
- ADR: docs/adr/2026-10-30-native-capability-routing.md
