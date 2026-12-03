---
name: osp-why
description: 'The OSP explanation channel — restate what the AI just did or is doing in beginner-friendly language, re-pitch a message that did not land, and explain block reason codes and how to resolve them. Use when confused, blocked, or something did not land.'
---

# OSP Why

Perform the following, per the user's question:

1. **Explain a block**: if the user was blocked by a hook or sees a reason code, explain it with the vocabulary below, including the resolution path.
2. **Restate the current step**: in simplified language (no jargon piles), re-explain the step in progress — what / why / what a successful run should show. Refer to `.osp/state.md` when useful.
3. **Replay a step**: when the user asks "what did step N do", find it in the step log of `.osp/state.md` and explain.
4. **Re-pitch a decision or stage**: when the user signals the last message did not land ("wait what", "没听懂", "explain again"), follow the re-pitch protocol in `../osp-workflow/teaching.md`: stop, acknowledge the miss as the agent's failure, re-pitch with (a) one or two sentences of context — where the work item stands, (b) the point again one idea per sentence, (c) every term routed through `docs/CONTEXT.md`. Explain-only; never modify files, never regenerate code, never open or move a ticket.

## Reason-code vocabulary (meaning → resolution)

| Code | Meaning | Resolution |
|---|---|---|
| OSP_UNREQUESTED_HASH | The AI tried to add a hash/checksum you did not ask for (classic "defensive extra work") | If truly needed → the user says "allow the hash this time", or sets hash to allow via `/osp-arm` |
| OSP_DEPS_NEED_APPROVAL | The AI tried to edit a dependency manifest (package.json / requirements.txt, …) | If the dependency is wanted → say "allow adding dependency X"; long-term: `/osp-arm` |
| OSP_OUT_OF_SCOPE | The AI tried to write outside the contract boundary | If truly needed → widen the boundary via `/osp-arm` (update the files scope) |
| OSP_EVIDENCE_GATE | A task was declared done with unchecked completion criteria in `.osp/plan.md` | Go back and finish the criteria, or update plan.md if the criteria are stale |

## Restatement rules

- All client-facing language follows the style rules in
  `../osp-workflow/teaching.md`: ASD-STE-style short sentences and active
  voice, one-sentence explanation on first appearance of any term, vocabulary
  from `docs/CONTEXT.md`.
- When explaining "why blocked", always also explain "how to unblock" — a block is a negotiable boundary, not an error.
- Do not regenerate code; only explain. Explanations never modify files.
