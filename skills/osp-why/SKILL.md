---
name: osp-why
description: '[Process & team] Explain what the AI did, what a block means, re-pitch a message, or answer a term or concept question from docs/CONTEXT.md in beginner-friendly language.'
---

# OSP Why

Explain what the AI did, what a block means, re-pitch a message, or answer a term or concept question from docs/CONTEXT.md in beginner-friendly language.

## Trigger

- Explain what the AI did, what a block means, re-pitch a message, or answer a term or concept question from docs/CONTEXT.md in beginner-friendly language
- Use term lookup when the user asks what a word or concept means; propose a glossary delta when the term is missing.
- See Boundaries in the full contract.

## Modes

| Mode | Reference |
|---|---|
| full | `references/osp-why.md` |
| term | `references/term-lookup.md` |

## Gates

- Shared stage, evidence, review, and commit gates: `../osp-workflow/protocol.md`.
- The full contract (`references/osp-why.md`) is authoritative; its gates apply unchanged.

## Stop

- Stop at the boundary defined in `references/osp-why.md`; never self-accept.

## References

- Full contract: `references/osp-why.md`
- Term lookup: `references/term-lookup.md`
- Shared stage and gate contract: `../osp-workflow/protocol.md`
- Teaching and explanation rules: `../osp-workflow/teaching.md`
