---
type: sad
version: 0.4.2
applies_to: 0.4.2
---

# Code conventions — naming

Authoritative source: [ADR 2026-12-06-code-naming-conventions](../../adr/2026-12-06-code-naming-conventions.md).
Advisory only — reviewers cite this page; no mechanical check, no gate.
Every rule mirrors existing repository code; each example is real.

## Principles (language-neutral)

1. Identifiers are readable ASCII; no invented abbreviations unless
   domain-standard (`url`, `id` are fine).
2. Actions are verb-first (`build_index`, `normalize_record`); entities are
   nouns (`WorklogReader`, `receipt`).
3. Immutable module-level values are constants; private/internal members carry
   the language's privacy marker.
4. File names mirror the entity they carry and keep the established repo
   prefixes: scripts `osp_<area>.py`, tests `test_osp_<area>.py`, skill
   directories `skills/<name>/SKILL.md` where `<name>` equals the SKILL.md
   front-matter `name`.
5. Fields crossing a file boundary — JSON, YAML, front-matter — are
   `snake_case` regardless of the writing language (`orca_session_id`,
   `work_item`, `commit_hash`).

## Language instantiation

| Object | Python | JavaScript (Node) |
|---|---|---|
| Function | `snake_case`, verb-first | `camelCase`, verb-first |
| Class / type | `PascalCase` | `PascalCase` |
| Variable | `snake_case` | `camelCase` |
| Constant (module level) | `UPPER_SNAKE` | `UPPER_SNAKE` |
| Private / internal | `_` prefix (`_append_worklog`) | closure or `#` member |
| Module / file | `snake_case` (`osp_worklog.py`) | lowercase (`roleloader.mjs`) |

Real examples from this repository: `_append_worklog`, `evidence_for_commit`,
`MAX_FILES = 8`, `osp_worklog.py`, `test_osp_worklog.py`, `roleloader.mjs`,
`skills/osp-workflow/osp-worklog.md`.

**Extending the table**: a new language (or a rule change) is one new row
amended through a new ADR — never an untracked edit.
