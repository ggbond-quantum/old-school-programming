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

## Bounded contexts

<Only when the project has more than one context. Link each context's own
CONTEXT.md and state the relationship.>
