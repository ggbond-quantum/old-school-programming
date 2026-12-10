---
name: osp-grill
description: "Bounded frontier questioning for problem definition. Print each round's questions and options in chat, use the host structured Q&A box (up to four questions), log the answers to the shared note, and update the problem-definition draft. At least one round; repeat until the eight-category frontier census closes; the cap is a ceiling, not a target."
---

# OSP Grill

## Overview and invariants

`osp-grill` turns the unresolved frontier of a problem definition into a small
number of decision-grade questions for the client.

- One round = one framing ticket = one attention touch.
- At most one open framing ticket at a time; the next round supersedes the
  previous.
- At most four questions per round; the tier caps are T-small 3, T-medium 5,
  T-large 10.
- The client owns the decisions; the agent owns question selection, options,
  recommendations, and logging.
- This skill writes the note and the problem-definition draft, never the PRD or
  the Spec.

## Minimum rounds and the no-skip rule

- Every client-framed delivery item runs **at least one round**. One round is
  the floor, not the target; repeat until the frontier census closes.
- There is **no client-skip waiver**. When the client asks to skip, record the
  request as a risk, keep the stage `blocked`, and present the minimum
  confirmation round. Do not write the Spec on a promise to ask later.
- A single round is valid only when its answer table closes every census row
  and the client confirmed the problem statement. T-medium and T-large normally
  need two or more rounds; never pad to a count.
- A child item that inherits a confirmed parent framing records the parent
  `D<n>` and may skip a new round until it adds a scope or acceptance decision.
  A pure fact lookup is not a delivery item and does not use this skill.

## When / When not

Use from `osp-problem-definition` Step 3, or standalone when a request has an
unresolved frontier.

Do not use for fact lookup (`osp-deep-recon`), open-ended ideation
(`osp-brainstorming`), or architecture/implementation decisions; route those to
the architect or engineer.

## Inputs

- `K<n>`, tier, the shared note directory, the problem-definition draft, prior
  answers, and evidence.
- The unresolved frontier from the Socratic ladder.

## Frontier selection

Keep only questions where:

- the answer changes the problem definition, scope, or acceptance;
- the file or codebase cannot answer it;
- the client can answer it.

Drop nice-to-know questions, questions already answered by a file, and
architecture/implementation questions.

Order by blocking → impact → dependency. Ask 1–4 questions per round; prefer 3;
never pad to four.

## Frontier census

Before the first round and after every round, `problem-definition.md` carries
the eight Socratic categories as a census:

| # | Category | Status | Evidence or answer | Owner |
|---|---|---|---|---|
| 1 | Problem and non-goals | client (D<n>) | ... | pm |
| 2 | Evidence and impact | evidence (file:line) | ... | pm |
| 3 | Users and scenarios | ... | ... | pm |
| 4 | Goal and success signal | ... | ... | pm |
| 5 | Scope and affected modules | ... | ... | pm |
| 6 | Environment and constraints | ... | ... | pm |
| 7 | Alternatives and prior attempts | ... | ... | pm |
| 8 | Assumptions and risks | ... | ... | pm |

- Status is exactly `evidence (file:line)`, `client (D<n>)`, or
  `not applicable (reason)`.
- A blank, `assumed`, or `unknown` row is an open question. If it passes the
  three filters above, it must appear in the next round; it cannot be closed by
  agent judgment.
- The census is the proof that "no questions" means "examined and answered",
  not "not looked".

## Question format

Chat block, one block per question:

```
Q1 — <title>
<2–3 sentences: why this matters, and which part of the problem definition changes>
A. <label> — <consequence>
B. <label> — <consequence>
C. <label> — <consequence>
Recommendation: <label> — <one-sentence rationale>
```

Host card:

- Question: the short title plus one background sentence.
- Options: two to four labels with consequences; the recommended option first
  and marked `(Recommended)`.
- The `Other` option is provided by the host; do not add it to the option list.
- Default single-select; `multiSelect` only when the question is genuinely
  multi-valued.
- Only when the main agent has no structured Q&A box, fall back to numbered
  chat options (`1A`, `1B`).
- Every question has exactly one recommendation. If the agent cannot recommend,
  the question is not ready for the card; return to exploration.

## Presentation mode

Read `client_interaction` from `.osp/plan.md`; default `direct` when absent.

**Delivery routes** (`feature`, `bug`, `refactor`, `experiment`, `mvp`):

- The PM worker lead presents the round in both modes: the Home **Needs you**
  item when the host has one, otherwise its chat.
- PM presents its own requirement round directly (`proxy: false`).
- A specialist prepares its round and writes the ticket `opened`; PM presents
  it verbatim (`presented_by: pm`, `proxy: true`) and returns the raw answer to
  that role, which records it and writes `answered`.
- PM may not rewrite, reorder, or add options. A specialist never opens a
  client channel in a delivery item.

**Decision routes** (`architecture`, `algorithm`):

- The decision lead presents its own round in its own channel
  (`proxy: false`) in both modes; no router or PM relays.

**Router-level rounds** (branch/workspace, merge, blocked item):

- The AM presents in `direct`; the relay PM presents because it is also the
  router.

**Fallback.** If the owner cannot present and the route lead must stand in, the
route lead presents verbatim and the ticket records `presented_by: <lead id>`
and `proxy: true`. Never fall back silently. A subagent that neither owns a
channel nor can invoke the host card returns the round to the route lead
instead of asking in chat.

## Round lifecycle

```
draft -> round_open(D<n>) -> answered -> evaluated
                                      |-> next_round (supersede D<n>)
                                      |-> done
                                      |-> blocked (open questions)
```

- Each round opens one framing ticket `D<n>` with a `questions` array.
- The next round supersedes the previous ticket; never leave more than one open
  framing ticket.
- Record the answers in `note.md` or `grill.md` before updating the
  problem-definition draft.
- `Other`: record the free text; if it changes a load-bearing assumption and the
  tier cap allows, ask one targeted follow-up in the next round; if it conflicts
  with a file fact, verify before accepting.
- Unanswered questions become open questions with an owner; if they block the
  definition, the stage is `blocked`, never silently assumed.
- Silence: the framing gate is mandatory; reversible sub-questions may proceed
  with a recorded assumption; blocking questions keep the stage `blocked`.

## Mandatory new rounds

Open another round when any of these is true:

- an answer changes scope, acceptance, or a non-goal;
- a new blocking frontier appears from the note, evidence, or the draft;
- the draft or Spec introduces a behavior or constraint with no confirmed
  answer;
- a file or code fact contradicts the client's answer (verify first, then re-ask
  if the conflict remains);
- an `Other` free text changes a load-bearing assumption.

A new round supersedes the previous ticket; it does not reopen a closed one.

## Answer table

Use `note.md` or `grill.md`:

```
| Q | Question | Options | Answer | Answer type | Rationale | Effect | Follow-up |
```

## Tier caps and stop

- T-small: at least 1, up to 3 rounds; T-medium: at least 1, up to 5; T-large:
  at least 1, up to 10.
- Each round: at most 4 questions; prefer 3; never pad.
- Stop only when all of these hold:
  - at least one round is recorded, or a parent-framing inheritance is
    recorded;
  - every census row is `evidence`, `client`, or `not applicable` — no blank,
    `assumed`, or `unknown`;
  - the client confirmed the problem statement in a recorded answer;
  - no blocking open question remains.
- The cap is a ceiling, not a target. Reaching it with an open frontier keeps
  the stage `blocked`; never fake done.

## Output and evidence

- Appended `note.md` / `grill.md`, updated `problem-definition.md`, the closed
  census, open questions, and the touch count.
- The Spec's framing section references the confirming `D<n>` and the closed
  census. A Spec without that reference is blocked.
- No durable document and no Handoff section; return to
  `osp-problem-definition`.
- Evidence: each round has a ticket, each answer is logged, the draft reflects
  the answer, and the ticket records `presented_by` and `proxy`.

## Boundaries

- No more than four questions per round; no general interview.
- No answering for the client; no silent assumptions.
- No architecture or implementation decisions; route them.
- No independent attention ticket per question; the round is one framing ticket.
- No PRD or Spec writing.
