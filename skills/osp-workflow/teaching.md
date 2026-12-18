# OSP Teaching Contract

Shared contract for everything written **for the client to read**: decision
briefs in ADRs and Algorithm Notes, checkpoint explanations, and `osp-why`
restatements. Route files own brief requirements and gates; this file owns
language rules and the re-pitch protocol. It contains no gate
of its own — enforcement lives where the brief is required.

## Two layers

- **Decision support** — equips one binding call; owned by the decision
  document (ADR or Algorithm Note) and the review skills; the brief lives in
  the primary document, never the ticket event.
- **Teaching** — builds understanding across sessions; suggestion-level,
  fully implemented by this page.

Term lookup is the `term` mode of `osp-why`: it reads `docs/CONTEXT.md` and
proposes a glossary delta when a project term is missing.

## Style rules (all client-facing text)

1. **ASD-STE-style language**: short sentences, active voice, one instruction
   per sentence. No nested clauses carrying decisions.
2. **Term-first-explanation**: the first appearance of any term carries a
   one-sentence explanation. Never stack two undefined terms in one sentence.
3. **Vocabulary source**: use the terms defined in `docs/CONTEXT.md`. Missing
   terms follow the term-lookup triage
   (`../osp-why/references/term-lookup.md`): project terms get a glossary
   delta; industry-general terms are explained in plain words, no delta.
   Never invent a private synonym.
4. **Brief word budget**: a decision brief or plain-language summary is
   ≤ 150 words. If it does not fit, split the decision — go back to the
   stage, not the word limit.
5. **No forward references**: the client must be able to decide from the
   brief alone; every fact the brief relies on is in the brief or the
   document.

## Re-pitch protocol

When the client signals a message did not land ("wait what", "没听懂",
"explain again"), or `osp-why` routes a restate request here:

1. **Stop.** Do not continue the previous explanation or add new content.
2. **Acknowledge** that the last message did not land. A failed explanation is
   the agent's failure, never the client's.
3. **Re-pitch** with, in order: (a) one or two sentences of context — where
   the item stands and why this matters now; (b) the point again, style rules
   above, one idea per sentence; (c) terms routed through `docs/CONTEXT.md` —
   undefined terms defined in plain words first; glossary deltas only for
   project terms (term-lookup triage).
4. **Explain-only**: a re-pitch follows the Explain-only boundary below.

## Explain-only boundary

All client-facing explanation — every `osp-why` mode, term lookup, and
re-pitch — is explain-only: never modify files, never regenerate code, never
open or move a ticket. A glossary delta is written only after the user
approves it.

## Checkpoint explanations

At checkpoints (e.g. an Architecture scan receipt or module map), attach a
plain-language note: **what** was produced, **why** it matters for the coming
decision, **what** comes next. Suggestion-level; same style rules; brevity
only.