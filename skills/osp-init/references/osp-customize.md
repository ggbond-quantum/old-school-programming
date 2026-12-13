---
name: osp-customize
description: 'Change how an OSP role behaves by editing roles/<id>/SOUL.md or roles/<id>/SKILL.md, then verifying by re-reading the package. Use when the user says "customize a role", "change a role persona or skills", "override role behavior", or "add a skill to a role".'
---

# OSP Customize

Translate a request into the smallest edit to one role package, show the diff,
write it only after approval, then prove it by re-reading the files. The package
files are canonical; there is no role server, database index, or `role.toml`.

## When to use / when not

Use for persona, skills-table, and procedure changes to one role under `roles/`.

Do not use to scaffold a new role (use the `builder` role), to change a role id
(an explicit manual migration, never implicit), or to edit shared skills under
`skills/osp-*/`. If the behavior lives in a shared skill, say so and retarget a
`## Skills` row instead.

## Preflight

List the folders under `roles/` (each is a role); read `roles/<id>/SOUL.md` and
`SKILL.md` in full. The folder name is the role id; there is no index to
reconcile. Confirm the target package exists.

## Step 1: Classify the intent

| Intent | Signal | Go to |
|---|---|---|
| Directed | one role, one named change | Step 4 |
| Exploratory | "what can I customize?" | Step 2, then Step 4 |
| Audit | review an existing deviation | Step 2; read the current value first |
| Cross-cutting | persona, skills table, or procedure | Step 3 with the user |

## Step 2: Discovery

List each `roles/<id>/` package and its name, title, and current `## Skills`
rows from `SOUL.md`. For an audit, lead with the named role and quote the current
line before proposing anything.

## Step 3: Choose the surface

| Surface | File | Fields | Use for |
|---|---|---|---|
| Persona | `roles/<id>/SOUL.md` | Identity, Principles | A rule that must hold in every capability |
| Skills | `roles/<id>/SOUL.md` `## Skills` | one row: skill, use-when, menu code | Entry points and responsibilities |
| Procedure | `roles/<id>/SKILL.md` | Overview, preflight, activation, boundaries | One step, one place |
| New role | `roles/<new-id>/` | scaffold then fill (`builder`) | No existing role fits |

- Every `## Skills` row names exactly one existing `skills/osp-*/SKILL.md` path.
- A menu code is optional; only the six user-facing entries carry one (`FT`,
  `BG`, `EX`, `MV`, `CA`, `AL`), and codes are unique.
- The folder name is the role id. Changing `name` or `title` keeps work logs
  attached by `role_id`; never change the id or delete/recreate the folder as a
  rename. A deliberate id change is an explicit manual migration (folder and
  `worklog.jsonl` together) documented in a migration Spec.
- The skills table is a responsibility extension, not a tool whitelist; never
  remove a row to restrict a capability. Never reintroduce `role.toml`.

## Step 4: Compose the smallest change

- Persona: replace the named Identity or Principle line; keep the rest
  byte-identical.
- Skills: edit one table row; add or remove one row at a time; retarget by
  changing only the skill path.
- Procedure: edit one `SKILL.md` section; do not rewrite a working section to
  change one line.

Example — add one skill row to the reviewer:

```diff
 | `osp-code-review` | Verify the worktree diff against the criteria and the evidence | CR |
+| `osp-doc-review` | Check the durable documents as one system | DR |
```

## Step 5: Show, confirm, write

Show the exact row or section and a diff when the file exists
(`git diff -- roles/<id>/SOUL.md`). Wait for an explicit yes; never overwrite
silently. Edit only the chosen surface: a persona edit does not retarget a
skill, and a skill edit does not rewrite the persona.

## Step 6: Verify and summarize

Re-read `SOUL.md` (changed row present, table well-formed) and `SKILL.md` for a
procedure change. Check that the folder name matches the role id, menu codes are
unique, and no `role.toml` exists. If the change is missing, the wrong package
was edited or the row is malformed: re-enter Step 4; never create a second source
of truth. State what changed, the file path, the verify output, and how to
revert.

## Done and evidence

- The diff was shown and approved.
- The re-read SOUL/SKILL shows the new row, line, or section.
- The summary names the file and the verification output.

## Boundaries

- No config layer and no override file; the package is the source of truth.
- No invented skills, menu codes, or table columns.
- No wholesale rewrite and no rename without cause; personal taste belongs in a
  new role, not a shared package.
- Never commit unless the user asks.
