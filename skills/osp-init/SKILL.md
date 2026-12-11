---
name: osp-init
description: '[Process & team] Initialize or reconfigure OSP: create or refresh .osp/ state, verify integrity with a read-only checker, distill the repo bootstrap contract from README, manifests, and CI, maintain the committed project-context agent instructions, and customize role behavior via role.toml and SKILL.md. Use on first entry, after a project structure change, when setup verification fails, when refreshing project context, or when customizing a role.'
---

# OSP Init

## Trigger

Use this skill when:

- the SessionStart hook says the project is not initialized;
- `.osp/` is missing or incomplete;
- the project structure changed and the architecture digest is stale.

Do not use it for dependency analysis, project scaffolding, or installing OSP
into another project.

## Preflight (required)

1. **Choose the project root.** If the directory is not in a git repository,
   use the current directory. If it is in a git repository and the current
   directory is not the top level, ask once: "Initialize the repository root or
   the current subdirectory?" Never silently choose the top level.
2. **Locate the init script.** Try in this order and use the first that exists:
   a. `.osp/install.json` → `osp_root` → `<osp_root>/scripts/osp_init.py`;
   b. `<project root>/scripts/osp_init.py`;
   c. this skill's own directory → `../../scripts/osp_init.py`.
   If none exists, stop and report "OSP payload not found" with the install
   command. Never continue with a guessed path. The SessionStart hook injects
   the same bundle root as `OSP_ROOT`; `/osp-init` records and validates it in
   `.osp/install.json`. Resolve `scripts/...` and `templates/...` against it;
   do not assume the project root.
3. **Refuse an unsafe `.osp`.** If `.osp` is a symlink or a regular file, stop.
   Do not delete it and do not write through it.
4. **Name the scenario.** Missing `.osp` = first init; `.osp` present but
   missing `contract.json` or `state.md` = partial completion; both present =
   refresh.

## Procedure

1. Run the script with the chosen root:
   `python "<resolved>/osp_init.py" --root "<project root>"`.
2. Do not hand-edit generated files. The script is idempotent: it preserves
   `contract.json`, `state.md`, and `kanban.md`; it rewrites the context
   digests and rescans capabilities on every run.
3. If the script reports failed writes, report them exactly. Do not retry with
   a destructive workaround.
4. The script prints its own `Check:` line from the read-only
   `scripts/osp_check.py`; do not repair or delete state by hand.

## Output contract

Render these seven fields in the user's language, in at most ten lines:

- **scenario**: first init / partial completion / refresh;
- **written**: files created or refreshed;
- **preserved**: files left untouched;
- **skipped**: files not written and why;
- **structure**: N directories / M files; git: yes (X commits) / no;
- **boundary and check**: directory-level only, no dependency analysis, no
  network; `check: ok` or `check: N issue(s)`;
- **next**: the handoff below.

Hard rules: never list a file as written if it was not; never claim a git
summary when git is absent or has no commits; a zero-directory project reads
"empty project, no structure yet"; do not expand the mermaid graph.

## Handoff

- Empty project (0 directories, 0 files) or no code files → `/osp-help`; the
  MVP route is reached through `/osp-triage`.
- Code files present, or the answer is unclear → `/osp-help`; use
  `/osp-status` for "where am I".
- Refresh → continue the original task; if there is none, use `/osp-status`.
- Do not recommend `/osp-arm` on a first initialization.

## Never

- Do not create source files, documents, a README, or a git repository; only
  `.osp/`.
- Do not overwrite existing `contract.json`, `state.md`, or `kanban.md`, and do
  not change the enforcement mode.
- Do not auto-install hooks, auto-arm, or auto-triage.
- Do not perform dependency analysis, make network calls, or install tools.
- Do not present the directory map as a dependency graph, and do not invent
  missing results.
- The checker is read-only: do not repair or delete state files.

## Merged references (K103)

| Mode | Reference | Absorbed from |
|---|---|---|
| bootstrap | `references/osp-bootstrap.md` | `osp-bootstrap` |
| project-context | `references/osp-project-context.md` | `osp-project-context` |
| customize | `references/osp-customize.md` | `osp-customize` |
