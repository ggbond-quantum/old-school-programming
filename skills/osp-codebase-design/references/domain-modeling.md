# OSP Domain Modeling

## Overview

Actively build and sharpen the domain model as design proceeds: challenge
terms, invent edge-case scenarios, write the glossary the moment a term
crystallises. Reading `CONTEXT.md` for vocabulary is not this skill.

## File structure

- `docs/CONTEXT.md` — glossary and bounded contexts; a glossary only, not a
  spec, scratch pad, or decision store.
- `CONTEXT-MAP.md` at the repository root — only with more than one bounded
  context; points to each context's `CONTEXT.md`.
- Create files lazily: first term or second context.

```markdown
# Context

## Glossary
| Term | Definition | Avoid |
|---|---|---|

## Bounded contexts
<Only when the project has more than one; link each context.>
```

## During the session

- Challenge terms that conflict with `CONTEXT.md`; ask which meaning is right.
- Sharpen fuzzy language: propose one canonical term, name the alternatives.
- Invent edge-case scenarios that force precision at concept boundaries.
- Surface code/model contradictions and ask which is right.
- Update `docs/CONTEXT.md` inline, never batched.
- Offer an ADR only when hard to reverse, surprising without context, and a
  real trade-off.

## OSP output

- `docs/CONTEXT.md`; `docs/sad/12_glossary.md` (glossary/bounded-contexts
  delta); `docs/sad/08_crosscutting_concepts.md` (naming rules);
  `docs/trd/<date>-<change>.md`; `docs/adr/<date>-<slug>.md` for a
  hard-to-reverse domain decision.
- The architect merges the SAD delta in `osp-architecture-design`; one writer
  per SAD file.

## Procedure

1. Read the problem definition, PRD, UX flows, ADRs, and relevant code.
2. List the load-bearing terms; resolve conflicts and fuzzy terms with the
   client using scenarios.
3. Write or update `docs/CONTEXT.md`, the glossary delta, and naming rules.
4. Offer an ADR only when the three conditions hold; return the glossary,
   delta, and open questions.

## Boundaries

- No implementation details, spec, or scratch pad in `CONTEXT.md`.
- No module interfaces or architecture spine; no code changes.
- No invented terms or definitions; ask the client.

## Done and evidence

- Every load-bearing term has one canonical entry and explicit alternatives.
- The glossary matches the PRD and code, or the conflict is an open question.
- Evidence: glossary path, delta path, ADR list, conflicts resolved or open.