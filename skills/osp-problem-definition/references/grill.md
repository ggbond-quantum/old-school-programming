# OSP Grill

## Purpose

Ask the open frontier one bounded round at a time until the picture can be
confirmed; never re-ask what brainstorming resolved.

## When / When not

Step 2 of problem definition, after brainstorming, and again when the repeat
finds a mismatch. Not for fact lookup, ideation, bugs, or architecture and
algorithm decisions; UI design details on a UI-bearing request are part of the
same frontier (`ui-design.md`).

## Question sources

An unanswered, contradictory, or assumed six-dimension item; an unanswered UI
design frontier item on a UI-bearing request; a mismatch the client named
during the repeat; an answer conflicting with code or a document. Never ask
what the repository or documents can answer.

## Round format

- At most **four questions per round**, one topic each.
- Every question carries a recommended answer and one sentence of why ("if
  unsure, take the recommendation" is valid); no recommendation, not ready.
- Numbered text with `Recommended: …`; the client replies under each number.
- Plain language; gloss any technical term at first use.
- The PM lists the round and marks the ticket `need you` in the Orca Home;
  the client types answers, the PM records them verbatim.

Tier caps: T-small 1–3 rounds, T-medium 1–5, T-large 1–10. A ceiling, not a
quota: stop when the frontier is empty; a cap reached with a blocking
question keeps the stage `blocked`; never fake done.

## Procedure

1. Build the round from the frontier, ranked by impact on scope and
   acceptance.
2. Present the numbered questions with recommendations and `need you`.
3. Record answers in `note.md` (or `grill.md` when tables outgrow it);
   update `problem-definition.md`.
4. Re-check the frontier: answered items leave; partial answers stay with
   the narrowed question.
5. Repeat within the cap, then hand the result to the repeat.

## Stop and failure rules

- Client silent on a blocking question, or cap reached with an open
  frontier: stage `blocked`, frontier recorded.
- Client wants to skip: record the risk, present the minimum confirmation
  round; never write documents on a promise to ask later.
- Conflict with the code: verify the code, record the conflict, ask the
  difference.

## Boundaries

- No question without a recommendation, over four per round, or answerable
  from the repository; no new dimension — the grill consumes the
  brainstorming frontier. No document written here; the repeat and `osp-prd`
  own the text.