---
id: adr-2026-12-06-code-naming-conventions
type: adr
work_item: K70
status: accepted
supersedes: null
owner: architect
created: 2026-12-06
---

# ADR: Code naming conventions (multi-language, advisory)

- Date: 2026-12-06
- Status: accepted

## Context

The only code-naming rules in the repo lived in the archived, superseded
`docs/trd/archive/2026-10-22-osp/conventions.md` (old runtime). The current SAD
8.5 covers document naming and dates but nothing at code level, so variable,
class, and function naming has no current authority. Every rule proposed below
is already practiced by existing code, so adoption is a capture-and-authorize
step, not a change.

## Decision

1. **Authority lives in `docs/sad/views/code-conventions.md`** (same pattern as
   `views/data-and-state.md`); SAD 8.5 keeps a one-line reference. Enforcement
   is advisory: review checklists may cite it; no mechanical check, no gate.
2. **Two layers**: five language-neutral principles, then a per-language
   instantiation table (Python, JavaScript). Adding a language means adding one
   table row through a new ADR — never ad-hoc edits.
3. **Cross-file data fields** (JSON, YAML, front-matter) are `snake_case`
   regardless of the implementation language (`orca_session_id`, `work_item`).
4. The osp-doc skill points code-naming questions at the conventions view.

## Plain-language summary (mandatory, <= 150 words)

Names in code follow one idea per language, two ideas everywhere. Everywhere:
readable ASCII, no invented abbreviations; things that act get verb-first
names, things that are get nouns; frozen values are constants; private things
carry the language's privacy marker; and any field written into a data file is
`snake_case` no matter which language wrote it. Per language: Python spells
functions and variables `snake_case`, classes `PascalCase`, constants
`UPPER_SNAKE`, privates with a `_` prefix; JavaScript spells functions and
variables `camelCase`, classes `PascalCase`, module files lowercase. Repo
carriers keep their established prefixes: `scripts/osp_<area>.py`,
`tests/test_osp_<area>.py`, `skills/<name>/SKILL.md` whose directory equals its
front-matter name. All rules are copied from what this repository already does.
Nobody is blocked by a machine for a bad name — reviewers flag it, the
conventions page is the reference, and a future language joins by ADR.

## Alternatives considered

- Put the rules in SAD 8.x itself — rejected: the section list is full and the
  content will grow with each language; the views file absorbs growth.
- A new `conventions` document type with template — rejected: naming rules are
  an invariant, not a dated per-change document.
- Mechanical lint in the commit gate — rejected: no lint infrastructure exists,
  real drift risk is low; the check seam can be added later without changing
  the authority.
- Keep only per-repo rules (no neutral principles) — rejected: the user wants
  future-language headroom; principles make new rows mechanical.

## Consequences

- Positive: one current authority for code naming; multi-language growth is a
  table row + ADR; zero enforcement cost.
- Negative / costs: naming drift is only caught by human review.
- Follow-ups: if a real drift appears, extend the advisory check into a
  mechanical one via a new ADR.
