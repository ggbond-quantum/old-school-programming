# ADR: Native capability routing

- Date: 2026-10-30
- Status: accepted

## Context

OSP governs the development process, but its trigger descriptions and role cards said nothing about Trae's native skills, plugins, MCP servers, and CLIs. Two failure modes followed: a broad OSP trigger could crowd out domain skills (Zotero, NVIDIA, browser, deployment, design, office documents), and a role subagent could start work without checking whether the tools its task needs exist. Neither failure leaves evidence, so both looked like normal work.

## Decision

Make native capability visible, routable, and preflight-checked, while keeping OSP process-only:

1. **Capability scan** — `scripts/osp_capabilities.py` scans project skills (`.trae/skills`, `.agents/skills`), user skills (`~/.trae-cn/skills`), builtin skills, plugin skills, installed plugins, MCP metadata/config, and common CLIs, then writes `.osp/capabilities.md` with a 12-domain handoff table, per-source counts, missing domains, scan scope, and an honest "filesystem and config scan only — no network" boundary. It degrades to a partial table instead of crashing.
2. **Init integration** — `scripts/osp_init.py` runs the scan and writes the table; the `osp-init` skill reports path, counts, and missing domains.
3. **Workflow routing** — `osp-workflow` step 5a reads the table, maps the task to domains, records `Required`/`Optional` lists in `.osp/plan.md`, blocks on a missing required capability, and puts both lists plus the preflight instruction into every dispatch prompt.
4. **Role preflight** — every `roles/*/SKILL.md` carries `## Preflight (required)`: verify required capabilities, return `BLOCKED: missing <capability>` and stop, report optional gaps, and run the grill check "if this task is not OSP-owned, who should it be handed to?"; an unanswerable check returns `ROUTING_GAP` and stops.
5. **Handoff sections** — the eight domain-overlapping skills name at least one external capability and say what they are not for.
6. **Evidence** — `tests/test_osp_routing.py` asserts static coverage (`N/N domains`), the eight Handoff sections, the workflow routing step, and Preflight + `ROUTING_GAP` in every role; `evals/README.md` documents a manual three-arm external-tool adoption test.

## Alternatives considered

- **No scan** — why not: roles keep starting without tools, and the crowding-out failure stays invisible.
- **Hard-block everything not OSP** — why not: OSP would swallow the domain work it is supposed to hand off, which is the exact failure this change removes.
- **Full inventory of every skill/plugin/MCP** — why not: the table would become a stale catalogue that costs context on every run; domains plus curated primary sources keep it readable and checkable.

## Consequences

- OSP is explicitly process-only; domain work is delegated to the detected native capability and recorded as evidence.
- External handoffs are first-class: a role can stop with `BLOCKED` or `ROUTING_GAP` and that stop is the correct outcome, not a defect.
- `.osp/capabilities.md` is generated, gitignored, and machine-specific — never hand-edited and never committed.
- Coverage is static (`12/12 domains` from the seeded list); real adoption is judged by the manual three-arm test, not a percentage.
- `code_intelligence` may list OSP's own `osp-graph`/`osp-eval` plugin copies under `also`; that is a process-tool caveat, not a handoff target.
