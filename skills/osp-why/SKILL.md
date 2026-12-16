---
name: osp-why
description: '[Process & team] Explain what the AI did, what a block means, re-pitch a message, or answer a term or concept question from docs/CONTEXT.md in beginner-friendly language.'
---

# OSP Why

Explain what the AI did, what a block means, re-pitch a message, or answer a term or concept question from docs/CONTEXT.md in beginner-friendly language.

## Trigger

- Use term lookup when the user asks what a word or concept means; triage missing terms and propose a glossary delta only for project terms.
- A hook blocked the user or a reason code appeared; the user asks to restate or replay the current step, or signals the last message did not land ("wait what", "没听懂", "explain again").

## Procedure

1. **Explain a block**: if the user was blocked by a hook or sees a reason code, explain it with the vocabulary below, including the resolution path.
2. **Restate or replay the current step**: re-explain the step in progress in simplified language (what / why / what a successful run should show), or find step N in the step log of `.osp/state.md` and explain it.
3. **Re-pitch a decision or stage**: when the user signals the last message did not land ("wait what", "没听懂", "explain again"), follow the re-pitch protocol in `../osp-workflow/teaching.md` (stop, acknowledge the miss as the agent's failure, re-pitch with brief context, one idea per sentence, and terms routed through `docs/CONTEXT.md`). Explain-only; never modify files, regenerate code, or open/move a ticket.
4. **Term lookup** (supporting doc `references/term-lookup.md`): when the user asks what a term or concept means ("what does X mean", "什么是 X", "explain X"), read the Glossary. Open `docs/CONTEXT.md` and search the Glossary case-insensitively; accept singular/plural and the "Avoid" alternatives as aliases. Answer from the glossary with the term, its definition, and the "Avoid" alternatives, plus one plain-language sentence that says what it means in this project; cite `docs/CONTEXT.md`.
5. **Ambiguous or multi-context term.** If the term has more than one meaning, or the project has bounded contexts, list the contexts and ask which one the user means. Never guess.
6. **Missing term — triage first.** Decide whether the term is **project-specific** (an OSP concept, or an industry term used in this project with a special meaning) or **industry-general** (a standard industry term with no project-specific meaning). When unsure, ask the user which sense they mean; never guess. An industry-general term is answered from general knowledge in plain words, said to be a general industry term and not a project glossary entry; do not propose a glossary delta. If the project uses the term with a special meaning, that meaning is project-specific and goes to step 7.
7. **Project-specific term.** Explain it in plain words, say that it is not in the glossary, and propose a glossary delta with three fields: **Term**, **Definition**, **Avoid**. Wait for explicit approval before writing it.
8. **Explain-only.** Term lookup never edits `docs/CONTEXT.md`, never modifies files, never regenerates code, and never opens or moves a ticket. The delta is written only after the user says to add it.

**Reason-code vocabulary (meaning → resolution)**

| Code | Meaning | Resolution |
|---|---|---|
| OSP_UNREQUESTED_HASH | The AI tried to add a hash/checksum you did not ask for (classic "defensive extra work") | If truly needed → the user says "allow the hash this time", or sets hash to allow via `/osp-arm` |
| OSP_DEPS_NEED_APPROVAL | The AI tried to edit a dependency manifest (package.json / requirements.txt, …) | If the dependency is wanted → say "allow adding dependency X"; long-term: `/osp-arm` |
| OSP_OUT_OF_SCOPE | The AI tried to write outside the contract boundary | If truly needed → widen the boundary via `/osp-arm` (update the files scope) |
| OSP_EVIDENCE_GATE | A task was declared done with unchecked completion criteria in `.osp/plan.md` | Go back and finish the criteria, or update plan.md if the criteria are stale |

## Gates

- Shared stage, evidence, review, and commit gates: `../osp-workflow/protocol.md`.
- Teaching rules (style, re-pitch protocol, term-first explanations, `docs/CONTEXT.md` vocabulary): `../osp-workflow/teaching.md`.
- Reason-code vocabulary owned here (`OSP_UNREQUESTED_HASH`, `OSP_DEPS_NEED_APPROVAL`, `OSP_OUT_OF_SCOPE`, `OSP_EVIDENCE_GATE`); every "why blocked" answer also explains "how to unblock" — a block is a negotiable boundary, not an error.
- All client-facing language follows the style rules in `../osp-workflow/teaching.md` (ASD-STE style, term-first explanations, vocabulary from `docs/CONTEXT.md`); term lookup uses short sentences, one idea per sentence, and a one-sentence explanation for any new term.
- Done evidence: the explanation or term answer, the cited `docs/CONTEXT.md` entry, and any proposed glossary delta awaiting explicit approval.

## Stop

- Explain-only: never modify files, regenerate code, or open/move a ticket; explanations never modify files.
- Never edit `docs/CONTEXT.md` without explicit approval of the glossary delta; do not propose a glossary delta for an industry-general term.
- Never guess a missing or ambiguous term, and never invent a reason code.
- Never self-accept.
