---
name: osp-init
description: '[Process & team] Initialize or reconfigure OSP: state, integrity, bootstrap contract, project context, and role customization.'
---

# OSP Init

Initialize or reconfigure OSP: state, integrity, bootstrap contract, project context, and role customization.

## Trigger

- Initialize or reconfigure OSP: state, integrity, bootstrap contract, project context, and role customization.
- The SessionStart hook says the project is not initialized; `.osp/` is missing or incomplete.
- The project structure changed and the architecture digest is stale.
- Not for dependency analysis, project scaffolding, or installing OSP into another project.

## Procedure

This is the full mode; `bootstrap`, `customize`, and `project-context` are Recipes.

### Preflight (required)

1. **Choose the project root.** If the directory is not in a git repository, use the current directory. If it is in a git repository and the current directory is not the top level, ask once: "Initialize the repository root or the current subdirectory?" Never silently choose the top level.
2. **Locate the init script.** Try in this order and use the first that exists: a. `.osp/install.json` → `osp_root` → `<osp_root>/scripts/osp_init.py`; b. `<project root>/scripts/osp_init.py`; c. this skill's own directory → `../../scripts/osp_init.py`. If none exists, stop and report "OSP payload not found" with the install command. Never continue with a guessed path. The SessionStart hook injects the same bundle root as `OSP_ROOT`; `/osp-init` records and validates it in `.osp/install.json`. Resolve `scripts/...` and `templates/...` against it; do not assume the project root.
3. **Refuse an unsafe `.osp`.** If `.osp` is a symlink or a regular file, stop. Do not delete it and do not write through it.
4. **Name the scenario.** Missing `.osp` = first init; `.osp` present but missing `contract.json` or `state.md` = partial completion; both present = refresh.

Run the script with the chosen root: `python "<resolved>/osp_init.py" --root "<project root>"`. Do not hand-edit generated files. The script is idempotent: it preserves `contract.json`, `state.md`, and `kanban.md`; it rewrites the context digests and rescans capabilities on every run. It also provisions the project-root `.gitignore`: created when missing, missing OSP volatile-state ignore lines appended, and left byte-for-byte untouched when complete. If the script reports failed writes, report them exactly; do not retry with a destructive workaround. The script prints its own `Check:` line from the read-only `scripts/osp_check.py`; do not repair or delete state by hand.

### Output contract

Render these seven fields in the user's language, in at most ten lines:

- **scenario**: first init / partial completion / refresh;
- **written**: files created or refreshed (may include the project-root `.gitignore` when it was created or appended);
- **preserved**: files left untouched (a complete `.gitignore` is preserved);
- **skipped**: files not written and why;
- **structure**: N directories / M files; git: yes (X commits) / no;
- **boundary and check**: directory-level only, no dependency analysis, no network; `check: ok` or `check: N issue(s)`;
- **next**: the handoff below.

Hard rules: never list a file as written if it was not; never claim a git summary when git is absent or has no commits; a zero-directory project reads "empty project, no structure yet"; do not expand the mermaid graph.

### Handoff

- Empty project (0 directories, 0 files) or no code files → `/osp-status` help (`../osp-status/references/help.md`); the MVP route is reached through `/osp-triage`.
- Code files present, or the answer is unclear → `/osp-status` help; use `/osp-status` for "where am I".
- Refresh → continue the original task; if there is none, use `/osp-status`.
- Do not recommend `/osp-arm` on a first initialization.

## Recipes

| Recipe | Read when |
|---|---|
| `references/bootstrap.md` | Bootstrap contract mode: run the L0 contract, verify steps, and compare a refresh |
| `references/customize.md` | Role customization mode: the smallest approved edit to one role package |
| `references/project-context.md` | Project-context mode: build, adopt, refresh, record, or audit the managed context block |

## Gates

- Shared stage, evidence, review, and commit gates: `../osp-workflow/protocol.md`.
- Done evidence: the `.osp/` state, the printed `Check:` line, and the seven output-contract fields in the user's language.
- The printed line is `check: ok` or `check: N issue(s)`; the checker is read-only.

## Stop

- Stop when the scenario is reported, the `Check:` line printed, and the handoff named.

### Never

- Do not create source files, documents, a README, or a git repository; only `.osp/` and the OSP ignore lines in the project-root `.gitignore`.
- Do not ignore the whole `.osp/` directory (kanban and worklogs are committed state), and do not modify, reorder, or delete user-authored `.gitignore` lines; only append missing OSP lines.
- Do not overwrite existing `contract.json`, `state.md`, or `kanban.md`, and do not change the enforcement mode.
- Do not auto-install hooks, auto-arm, or auto-triage.
- Do not perform dependency analysis, make network calls, or install tools.
- Do not present the directory map as a dependency graph, and do not invent missing results.
- The checker is read-only: do not repair or delete state files.
- Never self-accept.
