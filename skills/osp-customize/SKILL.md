---
name: osp-customize
description: 'Change how an OSP role behaves by editing .osp/roles/<id>/role.toml or .osp/roles/<id>/SKILL.md, then verifying by re-reading the package. Use when the user says "customize a role", "change a role persona or menu", "override role behavior", or "add a menu item".'
---

# OSP Customize

Translate a request into the smallest edit to one role package, show the diff, write it only after approval, then prove it by re-reading the files. The package files are canonical; there is no role server or database index.

## When to use / when not

Use for persona, activation, menu, and procedure changes to one of the roles under `.osp/roles/`.

Do not use to scaffold a new role (use the `builder` role), to change a role id (that is an explicit manual migration, never implicit), or to edit shared skills under `skills/osp-*/`. If the behavior the user wants lives in a shared skill, say so and offer a `prompt` menu item in the role instead.

## Preflight

1. List the folders under `.osp/roles/`; each folder is a role, and `role.toml` + `SKILL.md` are the canonical package.
2. Read `.osp/roles/<id>/role.toml` and `.osp/roles/<id>/SKILL.md` in full. The folder name is the role id; there is no database index to reconcile.
3. Confirm the target package exists; an id with no folder is not an edit target.

## Step 1: Classify the intent

| Intent | Signal | Go to |
|---|---|---|
| Directed | one role, one named change | Step 4 |
| Exploratory | "what can I customize?" | Step 2, then Step 4 |
| Audit | review an existing deviation | Step 2; read the current value first |
| Cross-cutting | could live in the persona or the procedure | Step 3, choose the surface with the user |

## Step 2: Discovery

List each `.osp/roles/<id>/` package and show its id, `name`, `title`, and current menu codes from `role.toml`. For an audit, lead with the role the user named and quote the current field before proposing anything.

## Step 3: Choose the surface

| Surface | File | Fields | Use for |
|---|---|---|---|
| Persona | `.osp/roles/<id>/role.toml` `[role]` | `role`, `identity`, `communication_style`, `principles` | A rule that must hold in every capability |
| Activation | `.osp/roles/<id>/role.toml` `[activation]` | `prepend`, `append`, `persistent_facts` | Setup steps and standing context |
| Menu | `.osp/roles/<id>/role.toml` `[[menu]]` | `code`, `description`, plus exactly one of `skill`, `prompt`, `capability` | Entry points |
| Procedure | `.osp/roles/<id>/SKILL.md` | activation order, menu behavior, checklist | One step, one place |
| New role | `.osp/roles/<new-id>/` | scaffold then fill | No existing role fits |

Field rules:

- `[role].id`, `name`, `title`, and `icon` are required strings; `principles` is a list.
- `[role].id` is fixed by hand and must equal the package folder name. `name`, `title`, `icon`, `role`, `identity`, and `communication_style` are display/persona fields: changing them keeps every work log attached by `role_id`. Never change the id or delete/recreate the folder as a rename; a deliberate id change is an explicit manual migration (folder, TOML id, and `worklog.jsonl` together) documented in `docs/plans/2026-11-03-role-id-migration.md`.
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

1. Show the full TOML block or the exact `SKILL.md` section, and a diff when the file already exists (`git diff -- .osp/roles/<id>/role.toml`).
2. Wait for an explicit yes. Never overwrite silently.
3. Edit only the chosen surface. A persona edit does not silently retarget a menu item, and a menu edit does not rewrite the persona.

## Step 6: Verify

1. Re-read `.osp/roles/<id>/role.toml`; the changed value or menu code must be present and the TOML must stay valid.
2. Re-read `.osp/roles/<id>/SKILL.md` for a procedure change.
3. Check that the folder name and `[role].id` still match and that menu codes are unique.
4. If the change is missing, the wrong package was edited or the field name is wrong. Re-enter Step 4; never create a second source of truth.

## Step 7: Summarize

State what changed, the file path, the verify output, and how to revert. For a new role, list the scaffolded paths and the sync result.

## Done and evidence

- The diff was shown and approved.
- The re-read TOML/SKILL shows the new value or menu.
- The summary names the file and the verification output.

## Boundaries

- No config layer and no override file; the package is the source of truth.
- No invented fields, menu codes, or skill names.
- No wholesale rewrite and no rename without cause. A display rename edits `name`/`title`/`icon`/persona fields; an id change is an explicit manual migration, never an implicit edit.
- Personal taste belongs in a new role, not in a shared package.
- Never commit unless the user asks.
