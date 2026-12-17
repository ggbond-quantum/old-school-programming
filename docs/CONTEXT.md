# Context

> Project glossary. A glossary only: no implementation details, no spec, no
> scratch pad. Create it when the first term is resolved; add a bounded-context
> section only when the project has more than one context.

## Glossary

| Term | Definition | Avoid |
|---|---|---|
| OSP bundle | The repository root as one versioned install unit: `skills/`, `scripts/`, `templates/`, `scripts/version.py`, `pyproject.toml`, and host manifests. | plugin, package, skills collection |
| Host manifest | A per-agent file that tells that agent how to load the bundle (Claude plugin, Agent Plugins, Gemini/Qwen extension, Trae local plugin, and so on). | config, plugin.json (when ambiguous) |
| OSP_ROOT | The absolute path of the installed bundle root; the SessionStart injection defines it and skills resolve `scripts/...` and `templates/...` against it. | repo root, project root |
| User scope | One bundle install for the machine, in the host's user-level plugin location. | global install |
| Project scope | A bundle install or enablement for one repository, only where the host supports it; it overrides user scope when both exist. | workspace install |
| Project wiring | The `/osp-init` step that records `osp_root`, writes `.osp/` state, and activates project hooks. | setup, bootstrap |
| Project home | `.osp/home/`, the project-local bundle copy used only for skill-only hosts. | install dir |
| Plugin hook | Hook events supplied by a host's plugin bundle rather than written into the project config. | native hook |
| Skill-only install | A host that copies skill folders but not the whole bundle; it needs the project home fallback. | skills install |
| Legacy plugin | A previously installed Trae/Claude plugin copy that may duplicate the current bundle. | old plugin |
| Governance layer | The OSP-owned process: work-item types, triage, routes, gates, evidence, attention, roles, board, state, worklogs, and document truth. | framework, workflow engine |
| Method layer | The OSP-owned coding methods absorbed from external specifications (TDD, review, framing, architecture design); support skills merge into the owner of their software-engineering phase (K103), each rule has one owner, and nothing is delegated back to an external method spec. | external method, adapter |
| Skill owner | A retained skill that runs one phase or work type; its `SKILL.md` carries the necessary procedure inline and lists optional method recipes in `references/`. | wrapper skill, container skill |
| Recipe | A method or route document under `skills/<owner>/references/` or `routes/`, listed in the owner's `## Recipes` table and loaded only when that recipe is chosen; filenames carry no `osp-` prefix. | merged reference, owner body |
| Internal contract | A mechanism document under `skills/osp-workflow/` (worklog) loaded by path and not registered as a skill. | hidden skill, private skill |
| Orca adapter | The only multi-agent adapter (`skills/osp-workflow/protocol.md`): placement, AM -> PM and PM -> specialist handoffs, events/triggers; dispatch mechanics in `skills/osp-dispatch/SKILL.md`, presentation in `skills/osp-attention/SKILL.md`. There is no interaction-mode field. | relay, direct mode, adapter mode |
| Capability layer | An installed MCP, a functionally non-overlapping plugin, or a functionally non-overlapping skill that executes something OSP does not implement; default preference is MCP, then plugin, then skill, then an OSP fallback. | tool, dependency |
| Role menu | A row in a role's `## Skills` table in `SOUL.md` that surfaces a common work responsibility; it extends the role and never restricts which tools or capabilities the role may use. | whitelist, permission |
| Capability routing | The mandatory check before planning that reads the per-agent capability inventory in `.osp/capabilities.md`, matches a task by name and description, and records capability, tool, fallback, and required/optional in `.osp/plan.md`. | tool discovery, optional check, domain matrix |
| Overlapping skill spec | An external skill whose function OSP already absorbed; it is not an OSP dependency and the client may remove it. | duplicate skill, dependency |
| Installed capability baseline | The machine's per-agent inventory of installed skills, plugins, MCP servers, and CLIs recorded in `.osp/capabilities.md`, not remote marketplace items. | available tools, environment |

> Governance layer, Method layer, Capability layer, Capability routing, Role
> menu, and Overlapping skill spec were accepted in the K84 ADR (2026-12-07).
> Skill owner, Merged reference, and Internal contract were accepted in the
> K103 phase-consolidation ADR (2026-12-11); K107 narrowed Internal contract to
> `worklog` and `extension` and re-registered `osp-attention` and
> `osp-watchdog` as skills; K124 retired the extension contract, so `worklog`
> is the only remaining internal contract. The 2026-12-17 dispatch ADR
> registered `osp-dispatch` as a shared AM/PM skill (38 skills) and dissolved
> `dispatch.md` into `protocol.md`, `osp-attention`, and the skill.

## Bounded contexts

<Only when the project has more than one context. Link each context's own
CONTEXT.md and state the relationship.>
