---
name: osp-doc
description: 'Scaffold a durable project document (Plan / ADR / Spec / PRD / TRD / SAD) from the canonical templates with date-based naming. Use when a task is large enough to deserve durable docs (T-medium and above).'
---

# OSP Doc

Perform the following:

1. Ask the user for (or infer from the task) the doc **type** — one of `plan` / `adr` / `spec` / `prd` / `trd` / `sad` — and a short **title**.
2. Build the name: `<yyyy-mm-dd>-<title>` where the date is today and the title is a lowercase ASCII hyphenated slug.
3. Read the canonical template(s) under `templates/` and create:
   - `plan` → single file `docs/plans/<name>.md` (from `templates/plan.md`)
   - `adr` → single file `docs/adr/<name>.md` (from `templates/adr.md`)
   - `spec` → single file `docs/specs/<name>.md` (from `templates/spec.md`)
   - `prd` → directory `docs/prd/<name>/` with all six files: index / business / features / user-flows / roadmap / structure
   - `trd` → single file `docs/trd/<name>.md` from `templates/trd-change.md`; a TRD is a per-change technical requirement, not a project-level design document
   - `sad` → directory `docs/sad/` from `templates/sad/` (index + twelve arc42 sections + `views/`); the SAD is one living document, so update it in place rather than creating a second copy
4. Copy template content into the new files. Fill a placeholder only where the user already gave the answer — leave the rest as placeholders for the user to decide.
5. Repeat the created paths to the user, then add the size-tier reminder: small fixes may skip durable docs entirely and just use `.osp/plan.md`; the tiers and reading guide are documented in `docs/README.md`.
6. For a PRD, note that sections are separate files so each role loads only what it needs — `index.md` is the navigation entry. A TRD is one file; a SAD is one living directory whose `index.md` is the reading entry.

Never invent a different naming scheme or location; the templates are canonical. A SAD carries only `type: sad`, `version`, and `applies_to` front-matter; do not add `id`, `status`, `owner`, `work_item`, or `supersedes`. After creation, suggest the natural next step: PRD → write business.md first; SAD → fill the reading paths and decision log first; TRD → context and affected SAD views first; Spec → acceptance criteria first.
