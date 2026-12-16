# OSP Teaching Contract

Shared contract for everything written **for the client to read**: decision
briefs in ADRs and Algorithm Notes, checkpoint explanations, and `osp-why`
restatements. Route files own the brief requirements and their gates; this file
owns the language rules and the re-pitch protocol. It contains no gate of its
own — enforcement lives where the brief is required.

## Two layers

- **Decision support** — equips the client to make one binding call. Owned by
  the document that records the decision (ADR or Algorithm Note) and by the
  review skills; durable (the brief lives in the primary document, never in the
  ticket event).
- **Teaching** — builds understanding across sessions. Suggestion-level; the
  material on this page is its whole implementation. Term lookup is the
  `term` mode of `osp-why`: it reads `docs/CONTEXT.md` and proposes a glossary
  delta when a project term is missing.

## Style rules (all client-facing text)

1. **ASD-STE-style language**: short sentences, active voice, one instruction
   per sentence. No nested clauses carrying decisions.
2. **Term-first-explanation**: the first appearance of any term carries a
   one-sentence explanation. Never stack two undefined terms in one sentence.
3. **Vocabulary source**: use the terms as defined in `docs/CONTEXT.md`. If a
   needed term is missing there, follow the term-lookup triage
   (`../osp-why/references/term-lookup.md`): a project term gets a glossary
   delta in `docs/CONTEXT.md`; an industry-general term is explained in plain
   words without a delta. Never invent a private synonym.
4. **Brief word budget**: a decision brief or plain-language summary is ≤ 150
   words. If it does not fit, the decision is too big or badly split — go back
   to the stage, not to the word limit.
5. **No forward references**: the client must be able to decide from the brief
   alone; every fact the brief relies on is in the brief or the document.

## Re-pitch protocol

When the client signals a message did not land ("wait what", "没听懂",
"explain again"), or `osp-why` routes a restate request here:

1. **Stop.** Do not continue the previous explanation or add new content.
2. **Acknowledge** that the last message did not land. A failed explanation is
   the agent's failure, never the client's.
3. **Re-pitch** with, in order: (a) one or two sentences of context — where the
   work item stands and why this point matters now; (b) the point again, in the
   style rules above, one idea per sentence; (c) every term routed through
   `docs/CONTEXT.md` — if a term lacks a definition there, define it in plain
   words first, then propose the glossary delta only for project terms
   (term-lookup triage).
4. **Explain-only**: a re-pitch never modifies files, never regenerates code,
   and never opens or moves a ticket.

## Checkpoint explanations

When the route lead presents intermediate artifacts at a checkpoint (for example an
Architecture scan receipt or a module map), attach a plain-language note:
**what** was produced, **why** it matters for the coming decision, **what**
comes next. Suggestion-level; same style rules; no word budget beyond brevity.
