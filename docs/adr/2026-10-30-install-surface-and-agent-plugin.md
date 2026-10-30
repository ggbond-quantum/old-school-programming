<!--
Template: ADR (Architecture Decision Record) | Word budget: aim <= 500 words. One decision per file.
Naming: docs/adr/<yyyy-mm-dd>-<title>.md.
Archive by superseding: never edit decided content — add a superseding ADR and flip Status.
-->

# ADR: install surface and agent plugin

- Date: 2026-10-30
- Status: accepted

## Context

The installer copied the same payload twice: `roles/`, a thin `scripts/`, and
`.trae/{rules,skills,templates}` into every project, while the Trae plugin at user
level already ships skills, rules, templates, and roles (K10 refactor). Projects
looked cluttered. Hook commands were anchored to a project script (K13) or relied on
a relative path, so a cwd change silently disabled them. Plugin versions drifted:
manifests said 0.1.2, `osp_package.VERSION` said 1.0.0, `pyproject.toml` and the
server said 0.1.0.

## Decision

1. Hook dispatch becomes a runtime feature: `server/hooks.py` holds the handlers and
   `osp hook` runs them; `scripts/osp_hook.py` stays only as a thin shim for this
   repo's own dev hooks and for older installs.
2. A wired project keeps only `.trae/hooks.json`, `.osp/config.json`,
   `.osp/install.json`, and the marked `.gitignore` block. The hooks file uses the
   literal `osp hook` command; install verifies it end-to-end and fails loudly when
   `osp` cannot be resolved.
3. Built-in roles are indexed from the runtime `roles/` when a project has no
   `roles/`; a project-level `roles/` overrides the same id. Work logs stay under
   `.osp/roles/`.
4. `osp install --agent <name>` installs the agent plugin at user level; Trae is the
   only adapter today (`~/.trae-cn/plugins/local/old-school-programming/<version>`),
   and unknown agents exit 2. Version 0.1.3 is unified across all manifests,
   `pyproject.toml`, and the server.
5. Reinstalling cleans only OSP-managed files from the previous `.osp/install.json`
   and old same-name plugin version directories; `roles/` is user data and is kept.

## Alternatives considered

- Keep a project-local `scripts/osp_hook.py` and anchor the absolute path — why not:
  it preserves the second copy of runtime code in every project and did not stop
  K13's cwd failure class by itself.
- `osp hook` without post-deploy verification — why not: an unresolved `osp` on
  PATH fails silently, which is exactly the failure mode this change must close.
- Keep seeding `roles/` per project — why not: it duplicates the user-level plugin
  payload and is the clutter the user reported; runtime fallback covers indexing.
- Ship only the plugin and drop the runtime copy of skills/rules — why not: `osp`
  must install the plugin offline from the install root, so the runtime needs the
  payload; the plugin registry is the user-facing copy.

## Consequences

- Positive: a wired project is a few files; one hook implementation; one version.
- Negative / costs: every install now depends on `osp` being resolvable at hook
  time; a running Trae process may need a restart before PATH picks up `bin/`.
- Follow-ups: more agent adapters (Claude Code, Codex) plug into the `--agent`
  seam; K13's anchoring work is superseded by the runtime verb plus verification.
