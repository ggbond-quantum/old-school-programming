# Spec: Plugin architecture refactor — commands become skills, multi-agent package

- Date: 2026-10-29
- Status: satisfied
- traces_to: none — T-medium
- Tech refs: TRD docs/trd/archive/2026-10-22-osp/

## Background

Trae's official plugin shape (`.trae-plugin/plugin.json` + `skills/`) supports skills only, not `commands/`. The 11 slash-command prompts therefore move into `skills/` as Agent Skills (`SKILL.md` with `name` + `description`), which Claude Code and Codex also read. A build step then assembles one portable `plugin/` tree with per-host manifests and the full OSP payload, and installs it into the local Trae registry.

## Acceptance criteria

- [x] C1 All 11 former command prompts exist as `skills/<name>/SKILL.md` with valid `name` + `description` frontmatter; `commands/` and `.trae/commands/` are gone.
  Evidence: `git show --stat a6a4c6e` shows 11 `commands/*.md => skills/*/SKILL.md` renames; `Test-Path commands` and `Test-Path .trae/commands` both return `False`; the frontmatter check over 31 skills reports `problems=0`.
- [x] C2 `python scripts/osp_package.py` builds `plugin/` containing `.trae-plugin/plugin.json`, `.claude-plugin/plugin.json`, `assets/osp.svg`, `AGENTS.md`, `README.md`, and the full payload (`skills/`, `roles/`, `templates/`, `rules/`, `scripts/`, `hooks/`); both manifests parse and point `skills` at `./skills/`.
  Evidence: `python scripts/osp_package.py --install` printed `built ...plugin (31 skills, 83 files)`; both manifest files were read and both carry `"skills": "./skills/"`; `plugin/` lists `.claude-plugin`, `.trae-plugin`, `assets`, `hooks`, `roles`, `rules`, `scripts`, `skills`, `templates`, `AGENTS.md`, `README.md`; `hooks/trae-hooks.json` and `assets/osp.svg` (301 bytes) exist.
- [x] C3 The packaged `skills/` count equals the source `skills/` count, and every packaged skill keeps its frontmatter name.
  Evidence: source `skills/` = 31 directories, `plugin/skills/` = 31 directories; a name check over all 31 pairs reports `checked 31 skills, problems=0`.
- [x] C4 The package is installed at `C:\Users\fred\.trae-cn\plugins\local\old-school-programming\1.0.0`; the installed manifest, asset, and at least one OSP skill are readable; `.success` is written.
  Evidence: `install` printed the registry path; the installed `.trae-plugin/plugin.json`, `assets/osp.svg` (301 bytes), and `skills/osp-workflow/SKILL.md` were read; `.success` (170 bytes) records `local:old-school-programming` version `1.0.0`.
- [x] C5 `scripts/osp_install.py` no longer copies `commands`; README, docs/README, and the TRD describe the new layout; `plugin/` is gitignored.
  Evidence: `PLUGIN_DIRS = ("rules", "skills", "templates")` and `PROJECT_SCRIPTS = ("osp_hook.py", "roleloader.mjs")` in `scripts/osp_install.py`; README "Skills" section and project-layout block list `skills/` + generated `plugin/`; TRD architecture/conventions rewritten in this write-back; `.gitignore` contains `plugin/` and self-ignores `.gitignore`.
- [x] C6 `uv run pytest -q` and `node --test` stay green; build, install, and frontmatter-validation outputs are recorded.
  Evidence: `116 passed, 1 warning`; `node --test` reports `tests 25 / pass 25 / fail 0`; build/install and frontmatter outputs are recorded in the C1–C4 evidence above.

## Write-back check

- [x] New decision? → ADR `docs/adr/2026-10-29-plugin-package-multi-agent.md` created.
- [x] Architecture/conventions changed? → TRD architecture/conventions rewritten for skills-only source + generated `plugin/`.
- [x] Structure changed? → `python scripts/osp_init.py`; kanban row to `done`.

## Out of scope

- Real Claude Code / Codex adapters beyond their manifests and `AGENTS.md`.
- Publishing to a remote marketplace or signing the package.
- Renaming existing skills or changing their procedures.
