# ADR: Plugin package — skills-only source, one generated multi-agent tree

- Date: 2026-10-29
- Status: accepted

## Context

Trae's official plugin manifest (`.trae-plugin/plugin.json`) declares a `skills` entry point only; it has no `commands` key. OSP carried its 11 slash-command prompts in `commands/`, mirrored into `.trae/commands/`, while `scripts/osp_install.py` copied only `rules`, `skills`, and `templates` (`PLUGIN_DIRS`). Claude Code and Codex read Agent Skills from `skills/<name>/SKILL.md` with `name` + `description` frontmatter. Two prompt shapes meant two drifting sources, and only the skills one is reachable through the official Trae plugin path.

## Decision

1. Make skills the single canonical prompt surface: every former command becomes `skills/<name>/SKILL.md` with valid `name` + `description`, and `commands/` is deleted.
2. `scripts/osp_package.py` builds one generated `plugin/` tree from the canonical directories (`skills/`, `roles/`, `templates/`, `rules/`, `scripts/`), copies `.trae/hooks.json` to `hooks/trae-hooks.json`, and writes `.trae-plugin/plugin.json`, `.claude-plugin/plugin.json`, `assets/osp.svg`, `AGENTS.md`, `README.md`. Both manifests point `skills` at `./skills/`.
3. `--install` copies that tree to `~/.trae-cn/plugins/local/old-school-programming/1.0.0` and writes `.success`.
4. Treat `plugin/` as build output: generated, gitignored, never hand-edited. `.gitignore` is itself self-ignored so that local ignore state stays local.

## Alternatives considered

- Keep `commands/` next to `skills/` — why not: the official manifest cannot reference it, and duplicate prompts drift.
- Check in `plugin/` as a second committed tree — why not: two payload copies drift and every skill edit doubles review noise.
- Use `.trae/` as the distributable — why not: `.trae/` is gitignored project wiring, not a versioned artifact; it has no version directory or `.success`.
- Ship a skills-only minimal package — why not: OSP needs roles, hooks, and scripts at runtime; a skills-only tree cannot run the workflow.

## Consequences

- Positive: one canonical source; Trae, Claude Code, and Codex read the same `SKILL.md` files; the package is reproducible with `python scripts/osp_package.py --install`.
- Negative / costs: a build step precedes local testing; the installed tree duplicates the repo payload.
- Follow-ups: real Claude Code/Codex adapters beyond manifests and `AGENTS.md`, plus signing and marketplace publishing, stay out of scope (Spec out-of-scope list).
