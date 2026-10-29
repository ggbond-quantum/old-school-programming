# Plan: Plugin architecture refactor

- Date: 2026-10-29
- Status: done
- Related: docs/specs/2026-10-29-plugin-architecture-refactor.md

## Goal

Make OSP installable as a standard Trae plugin while keeping one canonical skill source that Claude Code and Codex can also read.

## Scope

- In: 11 command prompts → skills; delete `commands/`; build `plugin/` with per-host manifests and the full payload; install to the local Trae registry; update installer/docs.
- Out: other-host adapters beyond manifests and `AGENTS.md`; marketplace publishing; skill renaming.

## Steps

1. Convert the 11 command prompts into `skills/<name>/SKILL.md`; delete `commands/` and `.trae/commands/` — evidence: 11 frontmatter checks pass, both paths absent.
2. Add `scripts/osp_package.py` and build `plugin/` — evidence: both manifests parse, payload directories exist, skill counts match.
3. Install the package to `C:\Users\fred\.trae-cn\plugins\local\old-school-programming\1.0.0` — evidence: installed manifest + skill readable, `.success` present.
4. Update `scripts/osp_install.py` (no `commands`), README, docs/README, TRD, `.gitignore` — evidence: grep finds no structural `commands` reference.
5. Run tests and the packaging/validation commands — evidence: pytest + node test green, command output recorded.
6. Write back: ADR, TRD, `osp_init`, Spec + `.osp/plan.md` checked, kanban done.

## Completion criteria

- [x] The Spec's C1–C6 all pass with recorded evidence.

## Risks

- Duplicated payload could drift → `plugin/` is generated and gitignored, never hand-edited.
- Trae may need a restart to see the new local plugin → report the path and restart note.
- Renaming would break existing references → keep the 11 skill names unchanged.

## Refs

- Spec: docs/specs/2026-10-29-plugin-architecture-refactor.md
- ADR: docs/adr/2026-10-29-plugin-package-multi-agent.md
