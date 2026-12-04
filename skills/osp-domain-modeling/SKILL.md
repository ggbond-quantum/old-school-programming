---
name: osp-domain-modeling
description: 'Build and sharpen the project domain model: glossary, bounded contexts, and precise terms. Use when discussing terminology, writing docs/CONTEXT.md, or recording a domain decision. Not for module interfaces, architecture invariants, or code changes.'
---

# OSP Domain Modeling

## Overview

Actively build and sharpen the project's domain model as the design proceeds.
Challenge terms, invent edge-case scenarios, and write the glossary the moment
a term crystallises. Merely reading `CONTEXT.md` for vocabulary is not this
skill; this skill is for changing the model.

## File structure

- `docs/CONTEXT.md` — the glossary and bounded contexts.
- `CONTEXT-MAP.md` at the repository root — only when the project has more than
  one bounded context; it points to each context's `CONTEXT.md`.
- Create files lazily: only when the first term or the second context exists.

```markdown
# Context

## Glossary
| Term | Definition | Avoid |
|---|---|---|

## Bounded contexts
<Only when the project has more than one; link each context.>
```

`CONTEXT.md` is a glossary only. It is not a spec, a scratch pad, or a
repository for implementation decisions.

## During the session

- **Challenge against the glossary.** If a term conflicts with
  `CONTEXT.md`, call it out and ask which meaning is correct.
- **Sharpen fuzzy language.** Propose a precise canonical term; name the
  alternatives it replaces.
- **Discuss concrete scenarios.** Invent edge cases that force precision about
  where one concept ends and another begins.
- **Cross-reference the code.** If the code disagrees with the stated model,
  surface the contradiction and ask which is right.
- **Update `docs/CONTEXT.md` inline.** Do not batch term resolutions; capture
  them as they happen.
- **Offer an ADR sparingly.** Only when the decision is hard to reverse,
  surprising without context, and the result of a real trade-off.

## OSP output

- `docs/CONTEXT.md` — glossary and bounded contexts.
- `docs/sad/12_glossary.md` — a **Glossary / bounded contexts** delta.
- `docs/sad/08_crosscutting_concepts.md` — naming rules when the domain fixes
  them.
- `docs/trd/<date>-<change>.md` — change-level technical requirements when the
  change needs one.
- `docs/adr/<date>-<slug>.md` — a hard-to-reverse domain decision.

The SAD delta is merged by the architect in `osp-architecture-design`; one
writer per SAD file.

## Procedure

1. Read the problem definition, PRD, UX flows, ADRs, and the relevant code.
2. List the terms that carry load in the problem or the design.
3. Resolve conflicts and fuzzy terms with the client; test them with scenarios.
4. Write or update `docs/CONTEXT.md`.
5. Write the TRD glossary delta and the naming rules when relevant.
6. Offer an ADR only when the three conditions hold.
7. Return the glossary, the delta, and the open questions.

## Boundaries

- No implementation details, no spec, no scratch pad in `CONTEXT.md`.
- No module interface design or architecture spine; those belong to
  `osp-codebase-design` and `osp-architecture-design`.
- No code changes.
- No invented terms or definitions; ask the client.
- No Handoff section; external routing belongs to the role preflight and
  `.osp/capabilities.md`.

## Done and evidence

- Every load-bearing term has one canonical entry and explicit alternatives to
  avoid.
- The glossary is consistent with the PRD and the code, or the conflict is an
  open question.
- `docs/CONTEXT.md` and the TRD glossary delta exist.
- A domain ADR exists only when the three conditions held.
- Evidence: the glossary path, the delta path, the ADR list, and the conflicts
  resolved or left open.
