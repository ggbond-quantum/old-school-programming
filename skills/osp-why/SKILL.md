---
name: osp-why
description: 'The OSP explanation channel — restate what the AI just did or is doing in beginner-friendly language, and explain block reason codes and how to resolve them. Use when confused or blocked.'
---

# OSP Why

Perform the following, per the user's question:

1. **Explain a block**: if the user was blocked by a hook or sees a reason code, explain it with the vocabulary below, including the resolution path.
2. **Restate the current step**: in simplified language (no jargon piles), re-explain the step in progress — what / why / what a successful run should show. Refer to `.osp/state.md` when useful.
3. **Replay a step**: when the user asks "what did step N do", find it in the step log of `.osp/state.md` and explain.

## Reason-code vocabulary (meaning → resolution)

| Code | Meaning | Resolution |
|---|---|---|
| OSP_UNREQUESTED_HASH | The AI tried to add a hash/checksum you did not ask for (classic "defensive extra work") | If truly needed → the user says "allow the hash this time", or sets hash to allow via `/osp-arm` |
| OSP_DEPS_NEED_APPROVAL | The AI tried to edit a dependency manifest (package.json / requirements.txt, …) | If the dependency is wanted → say "allow adding dependency X"; long-term: `/osp-arm` |
| OSP_OUT_OF_SCOPE | The AI tried to write outside the contract boundary | If truly needed → widen the boundary via `/osp-arm` (update the files scope) |
| OSP_EVIDENCE_GATE | A task was declared done with unchecked completion criteria in `.osp/plan.md` | Go back and finish the criteria, or update plan.md if the criteria are stale |

## Restatement rules

- Use ASD-STE-style simplified language: short sentences, active voice, one-sentence explanation on first appearance of any term.
- When explaining "why blocked", always also explain "how to unblock" — a block is a negotiable boundary, not an error.
- Do not regenerate code; only explain. Explanations never modify files.
