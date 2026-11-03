---
name: osp-customize
description: 'Change how an OSP role behaves by editing roles/<id>/role.toml or roles/<id>/SKILL.md, then verifying with roleloader sync and load. Use when the user says "customize a role", "change a role persona or menu", "override role behavior", or "add a menu item".'
---

# OSP Customize

Translate a request into the smallest edit to one role package, show the diff, write it only after approval, then prove it through the role server. The package files are canonical; `.osp/roles.db` is only a rebuildable index.

## When to use / when not

Use for persona, activation, menu, and procedure changes to one of the roles under `roles/`.

Do not use to scaffold a new role (`node scripts/roleloader.mjs new <id> ...` or the `builder` role), to change a role id (`osp role-rename` / `node scripts/roleloader.mjs rename-role`), to edit `.osp/roles.db`, or to edit shared skills under `skills/osp-*/`. If the behavior the user wants lives in a shared skill, say so and offer a `prompt` menu item in the role instead.

## Preflight

1. `node scripts/roleloader.mjs status`. If it reports "role server is not running", run `node scripts/roleloader.mjs serve`. `sync`, `list`, and `load` talk to the server and fail without it; `new` writes package files directly.
2. `node scripts/roleloader.mjs sync`. Read the final `N roles, E errors` line; stop if an error names the target package.
3. Read `roles/<id>/role.toml` and `roles/<id>/SKILL.md` in full. The folders under `roles/` are the role list; an id with no folder is a stale index row, never an edit target.

## Step 1: Classify the intent

| Intent | Signal | Go to |
|---|---|---|
| Directed | one role, one named change | Step 4 |
| Exploratory | "what can I customize?" | Step 2, then Step 4 |
| Audit | review an existing deviation | Step 2; read the current value first |
| Cross-cutting | could live in the persona or the procedure | Step 3, choose the surface with the user |

## Step 2: Discovery

`node scripts/roleloader.mjs list` prints each indexed role as `icon id title (N menu)` and a total. For each package-backed role show its id, name, title, and current menu codes. For an audit, lead with the role the user named and quote the current field before proposing anything.

## Step 3: Choose the surface

| Surface | File | Fields | Use for |
|---|---|---|---|
| Persona | `roles/<id>/role.toml` `[role]` | `role`, `identity`, `communication_style`, `principles` | A rule that must hold in every capability |
| Activation | `roles/<id>/role.toml` `[activation]` | `prepend`, `append`, `persistent_facts` | Setup steps and standing context |
| Menu | `roles/<id>/role.toml` `[[menu]]` | `code`, `description`, plus exactly one of `skill`, `prompt`, `capability` | Entry points |
| Procedure | `roles/<id>/SKILL.md` | activation order, menu behavior, checklist | One step, one place |
| New role | `roles/<new-id>/` | scaffold then fill | No existing role fits |

Field rules:

- `[role].id`, `name`, `title`, and `icon` are required strings; `principles` is a list.
- `[role].id` is fixed by hand and must equal the package folder name. `name`, `title`, `icon`, `role`, `identity`, and `communication_style` are display/persona fields: changing them keeps every work log attached by `role_id`. Never change the id or delete/recreate the folder as a rename; a deliberate id change is the explicit migration `osp role-rename <old> <new>` (repo: `node scripts/roleloader.mjs rename-role <old> <new>`) with `--dry-run` and `--yes`, documented in `docs/plans/2026-11-03-role-id-migration.md`.
- `[activation].prepend`, `append`, and `persistent_facts` are lists. A `file:` prefix means a path to read.
- A menu item needs `code` and `description` and exactly one action key. `skill` names a skill at `skills/osp-*/SKILL.md`; `prompt` is inline text.
- Never invent a field. If no field fits, say so and offer the nearest honest option: a `persistent_facts` entry, an activation step, a `SKILL.md` edit, or a new role.

Surface heuristic: persona for organization-wide facts and tone; menu for a new entry point or a retarget; `SKILL.md` for order or one step; activation for setup and reading material.

## Step 4: Compose the smallest change

Merge semantics:

- Scalars (`name`, `title`, `icon`, `role`, `identity`, `communication_style`) replace.
- Arrays (`principles`, `prepend`, `append`, `persistent_facts`) are whole values: append by adding an element, never by duplicating the field.
- Menu items are keyed by `code`: editing an existing code replaces that item; a new code appends.

Keep the diff sparse: untouched lines stay byte-identical, strings stay valid TOML, codes stay unique, and each item keeps exactly one action key. Never rewrite a working package to change one line.

Example — add a standing fact and sharpen one PM menu item:

```diff
 [activation]
-persistent_facts = []
+persistent_facts = ["file:docs/README.md"]

 [[menu]]
 code = "PRD"
-description = "Create, update, or validate a PRD — state your intent or the skill will ask"
+description = "Draft or revise the PRD against the six-file scaffold"
 skill = "osp-prd"
```

Before writing a `skill` action, confirm `skills/<name>/SKILL.md` exists. If it does not, retarget to an existing skill or write a `prompt` instead.

## Step 5: Show, confirm, write

1. Show the full TOML block or the exact `SKILL.md` section, and a diff when the file already exists (`git diff -- roles/<id>/role.toml`).
2. Wait for an explicit yes. Never overwrite silently.
3. Edit only the chosen surface. A persona edit does not silently retarget a menu item, and a menu edit does not rewrite the persona.

## Step 6: Verify

1. `node scripts/roleloader.mjs sync` must finish with zero errors and no error line for the target package (errors start with the package folder name, e.g. `pm:`). The role total is the indexed count, not proof of correctness; the `errors` count and the target package are what matter.
2. `node scripts/roleloader.mjs load <id>` must show the changed name, title, or menu codes (`menu: ...`).
3. For a field inside the bundle, run `node scripts/roleloader.mjs load <id> --json`; for a `SKILL.md` edit, inspect the bundle's `skill_md` value.
4. If the change is missing, the server was not synced, the field name is wrong, or the wrong package was loaded. Re-enter Step 4 with that output; never patch the database.

## Step 7: Summarize

State what changed, the file path, the verify output, and how to revert. For a new role, list the scaffolded paths and the sync result.

## Done and evidence

- The diff was shown and approved.
- `sync` reported zero errors, with no error line for the package.
- `load <id>` (or `--json`) showed the new value or menu.
- The summary names the file and the verification output.

## Boundaries

- No config layer, no override file, and no hand-edited `.osp/roles.db`; the package is the source of truth.
- No invented fields, menu codes, or skill names.
- No wholesale rewrite and no rename without cause. A display rename edits `name`/`title`/`icon`/persona fields and runs `sync`; an id change goes only through `osp role-rename` / `rename-role`, never a hand-edited id, folder, or database row.
- Personal taste belongs in a new role, not in a shared package.
- Never commit unless the user asks.
