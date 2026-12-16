# OSP Customize

Translate a request into the smallest edit to one role package, show the diff,
write it only after approval, then prove it by re-reading the files. The package
files are canonical; there is no role server, database index, or `role.toml`.

## When to use / when not

Use for persona and skills-table changes to one role package in the
OSP bundle under `roles/`. A host project does not need a project-level `roles/`
directory. Role packages are persona-only (`SOUL.md`); operating procedures
live in `skills/osp-*/SKILL.md`.

Do not use to change a role id
(an explicit manual migration, never implicit), or to edit shared skills under
`skills/osp-*/` as a side effect of a persona edit. If the behavior lives in a shared skill, say so and retarget a
`## Skills` row instead. To scaffold a new role, use the Role factory procedure
below (the `builder` role).

## Preflight

List the role folders in the OSP bundle (each is a role); read
`roles/<id>/SOUL.md` in full. The folder name is the role id;
there is no index to reconcile. Confirm the target package exists.

## Step 1: Classify the intent

| Intent | Signal | Go to |
|---|---|---|
| Directed | one role, one named change | Step 4 |
| Exploratory | "what can I customize?" | Step 2, then Step 4 |
| Audit | review an existing deviation | Step 2; read the current value first |
| Cross-cutting | persona, skills table, or procedure | Step 3 with the user |

## Step 2: Discovery

List each role package in the bundle and its name, title, and current
`## Skills` rows from `SOUL.md`. For an audit, lead with the named role and
quote the current line before proposing anything.

## Step 3: Choose the surface

| Surface | File | Fields | Use for |
|---|---|---|---|
| Persona | `roles/<id>/SOUL.md` | Identity, Principles | A rule that must hold in every capability |
| Skills | `roles/<id>/SOUL.md` `## Skills` | one row: skill, use-when, menu code | Entry points and responsibilities |
| Procedure | the owning `skills/osp-*/SKILL.md` | the skill's sections | One step, one place; never in the role package |
| New role | `roles/<new-id>/` | scaffold then fill (Role factory below) | No existing role fits |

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
- Procedure: edit one section of the owning `skills/osp-*/SKILL.md`; do not
  rewrite a working section to change one line. The role package stays
  persona-only.

Example — add one skill row to the reviewer:

```diff
 | `osp-code-review` | Verify the worktree diff against the criteria and the evidence | CR |
+| `osp-doc-review` | Check the durable documents as one system | DR |
```

## Step 5: Show, confirm, write

Show the exact row or section and a diff when the file exists
(`git diff -- roles/<id>/SOUL.md` in the OSP bundle checkout). Wait for an
explicit yes; never overwrite silently. Edit only the chosen surface: a persona
edit does not retarget a skill, and a skill edit does not rewrite the persona.

## Step 6: Verify and summarize

Re-read `SOUL.md` (changed row present, table well-formed), or the owning
skill for a procedure change. Check that the folder name matches the role id, menu codes are
unique, and no `role.toml` exists. If the change is missing, the wrong package
was edited or the row is malformed: re-enter Step 4; never create a second source
of truth. State what changed, the file path, the verify output, and how to
revert.

## Done and evidence

- The diff was shown and approved.
- The re-read file shows the new row, line, or section.
- The summary names the file and the verification output.

## Role factory (builder)

The `builder` role turns a rough vision of an agent into a lean,
outcome-driven role package. It is a role factory, not a delivery worker.

The three-type gradient — type is not chosen upfront; it emerges from
discovery and branches only at emit time:

- **Stateless** ships its whole identity in one persona file and handles
  isolated sessions.
- **Memory** ships a lean bootloader plus an append-only `worklog.jsonl`.
- **Autonomous** is a memory role plus a default wake behavior.

Activation:

1. **Detect intent.** Read the invocation for Create, Edit, or Analyze. When an
   existing package is handed over without an intent, present the three-way
   choice and route on the answer.
2. **Open the floor (interactive only).** Invite everything the user has in
   mind: who the agent is, how it should make them feel, the core outcome,
   examples, half-formed ideas, paths to existing agents. One soft "anything
   else?" surfaces what they almost forgot.
3. **Greet.** Greet the user by name.
4. **Route.** Create emits a new package; Edit changes specific behavior while
   preserving the design (the customize steps above); Analyze runs the quality
   lenses over the package and produces a report. For Create, reframe the
   gradient questions when they change the outcome.

| Intent | What it does |
| --- | --- |
| Create | Build a new role package, or rebuild an existing one from its core outcomes and persona |
| Edit | Change specific behavior while preserving the existing design |
| Analyze | Run the quality lenses over the package and produce a report |

Emitting a package:

- Write `roles/<id>/SOUL.md` with Basics (operating procedures live in the
  skills table, adopt the persona), a `## Skills` table (`Skill`,
  `Use when`, `Menu`), and the Identity and Principles sections. A role with no
  OSP skill says so in one line instead of an empty table.
- The package is persona-only: operating procedures belong in
  `skills/osp-*/SKILL.md`, never in the role package. No machine config, no
  `role.toml`, no per-role `SKILL.md`.
- Keep each `## Skills` row to one skill and one responsibility; use a menu
  code only for the six user-facing entries (`FT`, `BG`, `EX`, `MV`, `CA`, `AL`).
- Validate before declaring done: re-read `SOUL.md`; the package must pass
  without a `role.toml`.

## Boundaries

- No config layer and no override file; the package is the source of truth.
- No invented skills, menu codes, or table columns.
- No wholesale rewrite and no rename without cause; personal taste belongs in a
  new role, not a shared package.
- Never commit unless the user asks.
