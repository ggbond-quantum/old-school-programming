---
name: osp-init
description: '[Process & team] Initialize or reconfigure OSP: state, integrity, project context, and role customization.'
---

# OSP Init

## Trigger

- Initialize or reconfigure OSP; the SessionStart hook reports the project
  uninitialized, or `.osp/` is missing or incomplete.
- The project structure changed and the architecture digest is stale.
- Not for dependency analysis, scaffolding, or installing OSP elsewhere.

## Procedure

Full mode; `customize` and `project-context` are Recipes.

### Preflight (required)

1. **Project root.** Outside a git repository, use the current directory.
   Inside one but not at its top level, ask once: "Initialize the repository
   root or the current subdirectory?" Never silently choose the top level.
2. **Init script.** First that exists: `.osp/install.json` → `osp_root` →
   `<osp_root>/scripts/osp_init.py`; `<project root>/scripts/osp_init.py`;
   this skill's `../../scripts/osp_init.py`. None: stop, report "OSP payload
   not found" with the install command; never guess. The SessionStart hook
   injects the bundle root as `OSP_ROOT`; `/osp-init` records it in
   `.osp/install.json`. Resolve `scripts/...` and `templates/...` against it,
   not the project root.
3. **Unsafe `.osp`.** A symlink or regular file: stop; do not delete it or
   write through it.
4. **Scenario.** No `.osp` = first init; `.osp` without `contract.json` or
   `state.md` = partial completion; both present = refresh.

Run `python "<resolved>/osp_init.py" --root "<project root>"`. Never hand-edit
generated files. The script is idempotent: preserves existing state, rewrites
context digests, rescans capabilities, writes `config.json`, the full
capability inventory, and empty role worklogs when missing. It provisions one
managed block in the project-root `.gitignore` (`>> OSP Plugin` … `<< OSP
Plugin`): ignores `.osp/*` and re-includes the board, `plan.md`, and the role
worklogs so they sync; created, migrated from an earlier block, or
byte-identical when complete. Report failed writes exactly; no
destructive retry. It prints its own `Check:` line from the read-only
`scripts/osp_check.py`.

### Output contract

Seven fields, in the user's language, at most ten lines:

- **scenario**: first init / partial completion / refresh;
- **written**: files created or refreshed (may include `.gitignore`);
- **preserved**: files left untouched;
- **skipped**: files not written and why;
- **structure**: N directories / M files; git: yes (X commits) / no;
- **boundary and check**: directory-level only, no dependency analysis, no
  network; `check: ok` or `check: N issue(s)`;
- **next**: the handoff below.

Never list an unwritten file as written; never claim a git summary without
commits; a zero-directory project reads "empty project, no structure yet"; do
not expand the mermaid graph.

### Handoff

- Empty project or no code files → `/osp-status` help
  (`../osp-status/references/help.md`); the MVP route is reached through
  `/osp-triage`.
- Code files present, or unclear → `/osp-status` help ("where am I").
- Refresh → continue the original task; if none, `/osp-status`.
- Do not recommend `/osp-arm` on a first initialization.

## Recipes

| Recipe | Read when |
|---|---|
| `references/customize.md` | Role customization: the smallest approved edit to one role package |
| `references/project-context.md` | Build, adopt, refresh, record, or audit the managed context block |

## Gates

- Shared stage, evidence, review, and commit gates: `../osp-workflow/protocol.md`.
- Done evidence: the `.osp/` state, the printed `Check:` line, and the seven
  output-contract fields in the user's language.

## Stop

- Stop when the scenario is reported, the `Check:` line printed, and the
  handoff named.

### Never

- Do not create source files, documents, a README, or a git repository; only
  `.osp/` and the OSP managed block in the project-root `.gitignore`.
- Provision only the managed `>> OSP Plugin` / `.osp/` / `<< OSP Plugin`
  block; never modify, reorder, or delete user-authored `.gitignore` lines.
- Do not overwrite existing `contract.json`, `state.md`, or `kanban.md`; do not
  change the enforcement mode.
- Do not auto-install hooks, auto-arm, or auto-triage.
- Do not perform dependency analysis, make network calls, or install tools.
- Do not present the directory map as a dependency graph; do not invent
  missing results.
- The checker is read-only: do not repair or delete state files.
- Never self-accept.