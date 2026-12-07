---
id: spec-2026-12-07-capability-routing-minimal
type: spec
work_item: K85
status: active
supersedes: null
owner: architect
created: 2026-12-07
---

# Spec: Capability routing — per-agent capability inventory

- Date: 2026-12-07
- Status: active (built; awaiting the commit decision)
- traces_to: ADR `docs/adr/2026-12-07-skill-surface-and-external-tool-boundary.md`
- Tech refs: SAD 03/05/09/12; change TRD not required (skill prose and capability inventory only)

## Background

The K84 ADR keeps every OSP skill independent, dedups wording with one owner per
rule, and makes capability routing mandatory. Two earlier passes were rejected:
the first used a fixed 12-domain matrix with curated patterns and an overlap
list, which the client judged too mechanical; the second only scanned Trae CN
paths. The final model is an agent-aware inventory with no semantic
classification. The scan auto-detects installed agents, lists each agent's
skills, plugins, and MCP servers by name and description, and lets the agent
match a task itself. The compact triage file stays small; `--full` writes the
complete inventory.

## Acceptance criteria

- [x] `osp_capabilities.py` has no domain table, pattern matcher, overlap list,
      or missing-domain logic; `DOMAINS`, `_domain_sources`, `_is_overlap`,
      `_is_osp_skill`, and `_handoff_plugin_skills` are removed.
- [x] `scan` returns only the inventory: project skills, per-agent skills,
      plugins, and MCPs, the merged plugin and MCP totals, CLIs, and warnings.
- [x] A host registry auto-detects installed agents from their home directories;
      `--agents auto|all|<list>` overrides the selection; the non-Trae path is
      generic.
- [x] For every detected agent, the scan reads that agent's skills, plugins,
      and MCP configs: Trae CN, Claude Code, Codex, Qwen, CodeBuddy, Copilot,
      OpenCode, and the other supported hosts when present.
- [x] Compact `.osp/capabilities.md` shows the Agents counts table, every
      per-agent MCP by name, tool count, and description, and up to 20 plugins
      per agent with descriptions; skills are a count in compact.
- [x] `python scripts/osp_capabilities.py --full` writes
      `.osp/capabilities-full.json`, a compact JSON dictionary keyed by agent;
      each agent maps skill, plugin, and MCP names to descriptions only; the
      full file has no 20-item cap.
- [x] The full JSON is queried through `osp_capabilities.py --find` with
      optional `--agent`, `--kind`, and `--limit`; the compact file and the
      triage/workflow prose forbid reading the full file whole.
- [x] Neither file has a capability-domain, missing-domain, or optional-row
      section; the agent matches by name and description.
- [x] `osp-triage` step 6 and `osp-workflow` stage 6 read the inventory, match
      by name and description, prefer an MCP, then a functionally non-
      overlapping plugin or skill, then the OSP fallback; they require
      `capability`, `tool`, `fallback`, and `required|optional` before
      `.osp/plan.md` is written. A missing required capability is `BLOCKED`; a
      missing optional one records `none` and uses the fallback. Serena is
      optional (fallback: file reads + grep).
- [x] The role-menu extension rule appears in `docs/CONTEXT.md`, `README.md`,
      and the AM preflight: a menu is a responsibility extension, not a tool
      whitelist.
- [x] Tests cover auto-detection, per-agent skills/plugins/MCPs, the compact
      plugin cap, the full inventory, the absence of domain keys, and the
      capability-check fields; the Trae fixture, role preflight, and init
      integration still pass.
- [x] `python -m pytest` passes; the docs index check passes; no skill is
      merged or deleted.
- [x] Evidence recorded in the worklog and the Spec. Commit `aaaf278` passed
      the OSP commit gate; the architect worklog entry follows below.

## Evidence

- Commit `aaaf278` — 25 files; the gate archived
  `.osp/commit-history/20261207T122054Z-architect.json`.
- `.venv\Scripts\python.exe -m pytest -q` — 335 passed, 2 skipped.
- `.venv\Scripts\python.exe -m pytest tests/test_osp_capabilities.py -q` — 9
  passed.
- `.venv\Scripts\python.exe -m pytest tests/test_osp_init.py -q` — 22 passed,
  1 skipped.
- Detected agents on this machine: Trae CN, Claude Code, Codex CLI, Qwen Code,
  CodeBuddy, GitHub Copilot, OpenCode.
- Compact `.osp/capabilities.md` — 9.3 KB. Per-agent counts: Trae 310 skills /
  16 plugins / 8 MCPs; Claude 395 / 62 / 4; Codex 7 / 0 / 0; Qwen 58 / 1 / 0;
  CodeBuddy 796 / 242 / 3; Copilot 0 / 0 / 0; OpenCode 38 / 0 / 0. Totals: 321
  plugins, 14 MCP servers, 6/9 CLIs.
- Full `.osp/capabilities-full.json` — 237.4 KB (down from the 257.8 KB
  markdown); per-agent name → description maps for skills, plugins, and MCPs,
  no 20-item cap.
- Query smoke: `--find serena --limit 5` returned 2 matches (Claude and
  CodeBuddy plugins); `--agent trae --kind mcps --limit 5` returned 5 of 8.
  The agent reads these bounded results instead of the 237.4 KB file.
- Changed: `scripts/osp_capabilities.py`, `scripts/osp_init.py`,
  `scripts/osp_check.py`, `tests/test_osp_capabilities.py`,
  `tests/test_osp_agent_scan.py`, `tests/test_osp_routing.py`,
  `tests/test_osp_init.py`, `tests/test_osp_check.py`,
  `skills/osp-triage/SKILL.md`, `skills/osp-workflow/SKILL.md`,
  `roles/am/SKILL.md`, `README.md`, `docs/CONTEXT.md`,
  `docs/adr/2026-12-07-skill-surface-and-external-tool-boundary.md`,
  `docs/plans/2026-12-07-skill-surface-trim.md`,
  `docs/sad/05_building_block_view.md`, `docs/sad/07_deployment_view.md`,
  `docs/sad/09_architecture_decisions.md`, `docs/sad/12_glossary.md`,
  `docs/sad/views/data-and-state.md`, `.osp/capabilities.md`,
  `.osp/capabilities-full.json`, `.osp/plan.md`.

## Write-back check

- [x] No new ADR; this Spec implements the accepted K84 ADR.
- [x] SAD 05/09/12 updated for the inventory model; SAD 03 already names the
      capability file and the role-menu rule.
- [x] README external-tools section and role-menu note updated.
- [x] Docs index rebuilt and checked.
- [x] Board row K85 moves to `done` after every criterion is checked
      (commit `aaaf278`).
