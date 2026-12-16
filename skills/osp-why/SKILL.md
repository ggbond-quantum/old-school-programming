---
name: osp-why
description: '[Process & team] Explain what the AI did, what a block means, re-pitch a message, or answer a term or concept question from docs/CONTEXT.md in beginner-friendly language.'
---

# OSP Why

## Trigger

- A hook blocked the user, a reason code appeared, the last message did not
  land ("wait what", "没听懂", "explain again"), or the user asks what a term
  means.

## Procedure

1. **Explain a block**: use the vocabulary below; every answer includes the
   resolution path.
2. **Restate or replay**: re-explain the current step (what / why / expected
   result), or find step N in the `.osp/state.md` step log.
3. **Re-pitch**: follow `../osp-workflow/teaching.md` — acknowledge the miss,
   brief context, one idea per sentence, terms via `docs/CONTEXT.md`.
4. **Term lookup**: follow `references/term-lookup.md`; propose a glossary
   delta only for project terms, written only after explicit approval.

**Reason-code vocabulary (meaning → resolution)**

| Code | Meaning | Resolution |
|---|---|---|
| OSP_UNREQUESTED_HASH | The AI tried to add a hash/checksum you did not ask for | If truly needed → the user says "allow the hash this time", or sets hash to allow via `/osp-arm` |
| OSP_DEPS_NEED_APPROVAL | The AI tried to edit a dependency manifest (package.json / requirements.txt, …) | If the dependency is wanted → say "allow adding dependency X"; long-term: `/osp-arm` |
| OSP_OUT_OF_SCOPE | The AI tried to write outside the contract boundary | If truly needed → widen the boundary via `/osp-arm` (update the files scope) |
| OSP_EVIDENCE_GATE | A task was declared done with unchecked completion criteria in `.osp/plan.md` | Go back and finish the criteria, or update plan.md if the criteria are stale |

## Gates

- Shared stage, evidence, review, and commit gates: `../osp-workflow/protocol.md`.
- Teaching and explanation rules: `../osp-workflow/teaching.md`.
- Reason-code vocabulary owned here; every "why blocked" answer also explains
  "how to unblock" — a block is a negotiable boundary, not an error.
- Done evidence: the explanation, the cited `docs/CONTEXT.md` entry, and any
  glossary delta awaiting explicit approval.

## Stop

- Explain-only: never modify files, regenerate code, or open/move a ticket.
- Never edit `docs/CONTEXT.md` without explicit approval; no glossary delta
  for an industry-general term.
- Never guess a missing or ambiguous term, and never invent a reason code.
- Never self-accept.