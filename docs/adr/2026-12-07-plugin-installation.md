---
id: adr-2026-12-07-plugin-installation
type: adr
work_item: K74
status: accepted
supersedes: null
owner: architect
created: 2026-12-07
---

# ADR: One OSP bundle, installed by each host

- Date: 2026-12-07
- Status: accepted

## Context

OSP has two installation channels. `osp_install.py` writes Trae hooks and Git
hooks into a project ([osp_install.py](../../scripts/osp_install.py)), while
`osp_package.py` copies a generated plugin tree into a local registry
([osp_package.py](../../scripts/osp_package.py)). Skills reference
`scripts/...`, `templates/...`, and `roles/...` as if the project root were the
OSP checkout (`.osp/context/scans/K74-architecture-scan.md`), and the only
resolver is prose in `osp-init`
([skills/osp-init/SKILL.md](../../skills/osp-init/SKILL.md)).

The client wants OSP treated as one plugin bundle that coding agents install
directly from this repository at user or project scope. The `grilling` session
on 2026-12-07 and the full scan established: `npx skills` is skill-only and
cannot carry root scripts, templates, or hooks; `npx plugins` covers only some
hosts; no cross-agent standard carries hooks and arbitrary assets; and hosts
that install a plugin copy the whole directory but rarely expose a plugin-root
variable to skills. The scan also found a gap: ADR
[2026-12-06-osp-init-spec-v2](2026-12-06-osp-init-spec-v2.md) says init resolves
`osp_root` from `.osp/install.json`, but `osp_init.py` does not read that file
today.

## Decision

1. The repository root is the single versioned OSP bundle. `skills/`,
   `scripts/`, `templates/`, `scripts/version.py`, `pyproject.toml`, and every
   host manifest ship one version. Do not split the bundle into per-skill
   packages.
2. Each host installs the bundle with its own native command, directly from
   this repository; no official marketplace submission is required. Trae and
   Trae CN use the local plugin registry plus project wiring.
3. Honor each host's native install scopes. Document user-level install and,
   only where the host natively supports it, project-level install; where no
   project-level install exists, document user-level only and do not
   synthesize one. OSP state and Git hooks are always project-level; project
   scope overrides user scope when both exist. A user-scope install is inert in
   a project without `.osp/config.json`.
4. Define OSP_ROOT as the bundle root. Every SKILL.md carries a prelude that
   resolves `scripts/...` and `templates/...` against OSP_ROOT; Claude Code
   uses `${CLAUDE_PLUGIN_ROOT}` when defined, other hosts derive it from the
   skill directory.
   The SessionStart hook injects `OSP_ROOT=<absolute>` and `/osp-init` records
   and validates `osp_root` in `.osp/install.json`. Do not materialize
   `scripts/` or `templates/` by default; only skill-only installs may fall
   back to a project-local `.osp/home/` copy through `/osp-init`, with OSP_ROOT
   pointing at that home.
5. Ship hooks inside the plugin where the host supports plugin hooks; use
   `osp_install.py` for hosts that do not. Plugin-native hooks use the host's
   expandable root token or a plugin-relative path; installer-written hooks use
   absolute paths anchored at OSP_ROOT, recorded in `.osp/install.json`, and
   verified from a foreign cwd. The installer records every OSP hook it writes
   and skips a host config that already carries one. No host receives duplicate
   OSP hooks. Git hooks remain the universal commit gate.
6. Detect legacy Trae/Claude plugin artifacts and old hook commands; report
   them. Never delete user files without `--remove-legacy-plugin` and an
   explicit confirmation after listing absolute paths.
7. Roles remain manually created; the installer does not seed role packages.
8. Verify manifests and hook adapters with golden tests; smoke-test Trae CN and
   Claude Code on this machine; label all other hosts config-level verification.

## Plain-language summary (mandatory, ≤ 150 words)

Today OSP is installed in two different ways, and the skills assume they live
inside the OSP repository. That breaks as soon as another coding agent installs
the project as a plugin. This decision makes OSP one package: the whole
repository, with its skills, scripts, templates, and hooks, installed by each
agent's own plugin command. Users install it with the scope their agent
supports; if an agent has no project-level install, user-level is the documented
option. Skills will be told where the package root
is, so `scripts/` and `templates/` keep working without moving any file. Hooks
travel with the package where the agent supports that; otherwise the installer
writes them. The cost is per-host manifests and tests. The benefit is one
truthful install model instead of two channels and a path guess.

## Alternatives considered

- Install skills through `npx skills` only — rejected: it cannot carry root
  `scripts/`, `templates/`, or hooks, so the bundle would still be split.
- Ship host-native plugins only — rejected: several hosts have no declarative
  plugin bundle (Windsurf, Goose), OpenCode uses code plugins rather than an
  asset bundle, and Trae has no project-scope full plugin.
- Move `scripts/` and `templates/` into skill folders — rejected: the shared
  import graph would fork, and the architecture would be fragmented.
- Always materialize scripts and templates into each project — rejected:
  duplicates the runtime and creates version drift; keep it as a fallback only.
- Publish to official marketplaces — rejected as a requirement: direct
  repository installs work and avoid a release gate we do not control.

## Consequences

- Positive: one versioned unit; direct-from-repository installs; consistent
  path resolution across hosts; no forced asset migration.
- Negative / costs: every host manifest is a maintenance surface; a user-scope
  install can be inert until project wiring; some hosts require
  config-level-only verification; user-only hosts get no project-level plugin
  install, and OSP does not emulate one.
- Rollback / containment: `--uninstall` removes only recorded managed entries;
  reinstall the previous version to roll back; nothing is deleted
  automatically, and legacy removal is explicit.
- Follow-ups: fix `osp_init.py` to honor `.osp/install.json` as ADR
  2026-12-06 §4 already claims; add golden tests per host; update SAD 05/06/07,
  `views/data-and-state.md`, and the decision log at write-back.

## Amendment 2026-12-07 (decomposition)

The OSP_ROOT prelude is delivered once by the SessionStart injection rather
than edited into every SKILL.md. Skill files keep their existing `scripts/...`
and `templates/...` references and resolve them against the injected OSP_ROOT.
This keeps the path-contract child within the T-medium cap and does not change
the decision.
