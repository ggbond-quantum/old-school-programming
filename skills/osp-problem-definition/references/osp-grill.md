# OSP Grill

## Purpose

Ask the open frontier of a problem, one bounded round at a time, until the
picture can be confirmed. The grill does not re-ask what brainstorming resolved.

## When / When not

Use as step 2 of problem definition, after brainstorming, and again when the
repeat finds a mismatch.

Do not use it for fact lookup, feature ideation, bug reproduction, or a decision
that belongs to architecture or algorithm.

## Question sources

- A six-dimension item that is unanswered, contradictory, or only assumed.
- A mismatch the client named during the repeat.
- A client answer that conflicts with the code or a document.

Never ask a question the repository, the documents, or the code can answer.

## Round format

- At most **four questions per round**; one topic per question.
- Every question carries at least one recommended answer and one sentence of
  why. "If you are unsure, take the recommendation" is a valid answer.
- List every question in the session as numbered text, with its recommendation
  marked `Recommended: …` and one line of why; the client replies by typing
  under each number.
- Plain language; gloss any technical term the first time it appears.
- A question without a recommendation is not ready for the round.
- The PM lists the round in the session and marks the ticket `need you` in the
  Orca Home. The client types the answers; the PM records them verbatim.

## Tier caps

| Tier | Rounds |
|---|---|
| T-small | At least 1, up to 3 |
| T-medium | At least 1, up to 5 |
| T-large | At least 1, up to 10 |

The cap is a ceiling: stop as soon as the frontier is empty. A cap reached with
a blocking question keeps the stage `blocked`; never fake done.

## Procedure

1. Build the round from the frontier, ranked by impact on scope and acceptance.
2. Present the numbered questions with their recommendations and the `need you`
   marker.
3. Collect the typed answers; record them in `note.md` (or `grill.md` when the
   tables outgrow it) and update `problem-definition.md`.
4. Re-check the frontier: an answered item leaves it; a partial answer stays
   with the narrowed question.
5. Repeat within the tier cap, then hand the result to the repeat.

## Stop and failure rules

- Client silent on a blocking question: stage `blocked`, frontier recorded.
- Client wants to skip the grill: record the risk and present the minimum
  confirmation round; never write documents on a promise to ask later.
- The cap is reached with an open frontier: stage `blocked`.
- A conflict with the code: verify the code, record the conflict, and ask the
  difference.

## Boundaries

- No question without a recommendation, no more than four per round, and no
  question the repository can answer.
- No new dimension invented in the grill; it consumes the brainstorming frontier.
- No document is written here; the repeat and `osp-prd` own the text.
