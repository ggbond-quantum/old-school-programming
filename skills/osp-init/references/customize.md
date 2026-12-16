# OSP Customize

The smallest edit to one role package; show the diff, write only after
approval, verify by re-reading. Package files are canonical: no role server,
database index, or `role.toml`. Packages under `roles/` are persona-only
(`SOUL.md`); procedures live in `skills/osp-*/SKILL.md`.

Preflight: list the role folders (folder name = role id), read
`roles/<id>/SOUL.md` in full, confirm the target exists.

## Step 1: Classify the intent

| Intent | Signal | Go to |
|---|---|---|
| Directed | one role, one named change | Step 3 |
| Exploratory | "what can I customize?" | list packages, then Step 3 |
| Audit | review an existing deviation | quote the current line first |
| Cross-cutting | persona, skills table, or procedure | Step 2 with the user |

For audit or exploration, list each package's name, title, and `## Skills`
rows.

## Step 2: Choose the surface

| Surface | File | Use for |
|---|---|---|
| Persona | `roles/<id>/SOUL.md` (Identity, Principles) | A rule that must hold in every capability |
| Skills | `roles/<id>/SOUL.md` `## Skills` row | Entry points and responsibilities |
| Procedure | the owning `skills/osp-*/SKILL.md` | One step, one place; never in the role package |
| New role | `roles/<new-id>/` | No existing role fits (Role factory below) |

- Each `## Skills` row names exactly one existing `skills/osp-*/SKILL.md`.
  Menu codes are optional, unique, and only on the six user-facing entries
  (`FT`, `BG`, `EX`, `MV`, `CA`, `AL`).
- Changing `name`/`title` keeps work logs attached by `role_id`; never change
  the id or delete/recreate the folder as a rename. A deliberate id change is
  a manual migration (folder + `worklog.jsonl`) documented in a migration
  Spec.
- The skills table extends responsibility, not a tool whitelist; never
  remove a row to restrict a capability. Shared-skill behavior is retargeted
  via a `## Skills` row, not edited in place.

## Step 3: Compose the smallest change

Persona: replace the named Identity/Principle line, keep the rest
byte-identical. Skills: one row at a time; retarget by changing only the
skill path. Procedure: edit one section of the owning skill.

Example — add one skill row to the reviewer:

```diff
 | `osp-code-review` | Verify the worktree diff against the criteria and the evidence | CR |
+| `osp-doc-review` | Check the durable documents as one system | DR |
```

## Step 4: Show, confirm, write, verify

Show the exact row/section and a diff (`git diff -- roles/<id>/SOUL.md`);
wait for an explicit yes. Edit only the chosen surface, then re-read
`SOUL.md` (changed row present, table well-formed) or the owning skill;
check folder name = role id, unique menu codes, no `role.toml`. If malformed,
re-enter Step 3. Done evidence: approved diff, re-read file, and a summary
naming the file, the verify output, and how to revert.

## Role factory (builder)

`builder` turns a rough agent vision into a lean, outcome-driven package; it
is not a delivery worker. The gradient branches only at emit
time: **Stateless** (whole identity in one persona file, isolated sessions),
**Memory** (lean bootloader plus append-only `worklog.jsonl`),
**Autonomous** (a memory role plus a default wake behavior).

Activation: detect Create / Edit / Analyze (an existing package with no
stated intent gets the three-way choice). Open the floor: who the agent is,
the core outcome, examples, ideas, paths to existing agents; one soft
"anything else?". Create emits or rebuilds from core outcomes and
persona; Edit preserves the design (steps above); Analyze runs the quality
lenses and reports.

Emit: `roles/<id>/SOUL.md` with Basics, a `## Skills` table (`Skill`,
`Use when`, `Menu`), Identity and Principles; a role with no OSP skill says
so in one line instead of an empty table. Persona-only; one skill and one
responsibility per row. Validate by re-reading `SOUL.md` before done.

## Boundaries

- No config layer or override file; no invented skills, menu codes, or
  columns. No wholesale rewrite or rename without cause; personal taste
  belongs in a new role. Never commit unless the user asks.