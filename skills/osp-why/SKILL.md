---
name: osp-why
description: '[Process & team] Explain what the AI did, what a block means, re-pitch a message, or answer a term or concept question from docs/CONTEXT.md in beginner-friendly language.'
---

# OSP Why

Explain what the AI did, what a block means, re-pitch a message, or answer a term or concept question from docs/CONTEXT.md in beginner-friendly language.

## Trigger

- Explain what the AI did, what a block means, re-pitch a message, or answer a term or concept question from docs/CONTEXT.md in beginner-friendly language
- Use term lookup when the user asks what a word or concept means; triage missing terms and propose a glossary delta only for project terms.
- See Boundaries in the full contract.

## Modes

| Mode | Reference |
|---|---|
| full | `references/osp-why.md` |
| term | `references/term-lookup.md` |

## Gates

- Shared stage, evidence, review, and commit gates: `../osp-workflow/protocol.md`.

## Stop

- Stop at the boundary defined in `references/osp-why.md`; never self-accept.

## References

- Teaching and explanation rules: `../osp-workflow/teaching.md`
