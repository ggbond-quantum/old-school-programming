# OSP Brainstorming

## Purpose

Build the complete picture of a request before any question reaches the client.
The agent fills what it can from the request and the repository, asks only what
it cannot, and never asks the client to speak engineering.

## When / When not

Use as step 1 of problem definition, at a new-project kickoff, or when a request
is too vague to specify. Do not use it to generate feature options, reproduce a
bug, decide architecture, or look up a fact; route those to their work types.

## The six dimensions

| Dimension | Ask the client (plain language) | Infer first | Record |
|---|---|---|---|
| External entities | Who uses it? In what situation? How do they cope today? Which step hurts most? | Roles, triggers, frequency, current workaround and its cost | Users, scenarios, alternatives, the pain |
| Domain and route | Which industry or business? Any rules or standards? Phone, web, desktop, or background? | Domain rules, candidate capabilities, language and stack (a default for a new project; the repository for an existing one) | Domain constraints, implementation route, `[ASSUMPTION]` where unknown |
| Objects and contracts | What "things" live in the system? How do they interact? Must it connect to payments, messages, hardware, or another system? | Entities, boundaries, integrations, protocols | Object list, boundaries, external interfaces |
| Data | What must be stored? For how long? Who may see it? What if it is lost? Offline or several devices? | Data classes, storage location, retention, sensitivity, backup | Data list, lifecycle, storage and access |
| Quality constraints | How many users at once? How slow is too slow? May it stop on failure? Privacy/compliance? Which devices? How would you know it broke? | Performance, security, reliability, scalability, cost, compatibility, observability, each as one testable sentence | One target and one evidence per constraint |
| Acceptance and tests | What counts as success? Three most typical situations? What counts as failure? | Acceptance themes, three to five test scenarios (normal, edge, failure) | Acceptance themes, scenarios, evidence |

## Non-technical rules

1. Start with the person and the situation; technical questions come later.
2. Gloss every term the first time it appears.
3. For a technical choice, offer two or three options with one recommendation
   and one sentence of cost. If the client says "I do not know", take the
   recommendation and tag `[ASSUMPTION]`; do not ask twice.
4. Express a parameter as a consequence: not "QPS 1000" but "1,000 people click
   at once and the page must answer within two seconds".
5. Ask at most four questions per exchange, one dimension at a time.
6. For an existing project, read the repository first and cite `file:line`; ask
   only about gaps or conflicts with the code.
7. Never ask the client to pick a language or an algorithm; propose a default
   and explain the consequence of changing it later.

## Procedure

1. Read the request, the living PRD, the repository, and
   `.osp/capabilities.md`.
2. Fill the six dimensions internally; mark each answered by evidence, needs the
   client, or `N/A` with a reason.
3. Ask the "needs the client" items, one dimension at a time, with a
   recommendation.
4. Record answers, evidence, and assumptions in `problem-definition.md`; append
   the exchange to `note.md`.
5. Hand the remaining items to the grill as its frontier.

Tier behavior: T-small compresses to who/situation, success signal, scope, and
the one constraint that matters, inferring the rest with `[ASSUMPTION]` tags;
T-medium/T-large walk all six dimensions, and T-large also checks integration,
data governance, and compliance explicitly.

## Output and boundaries

A six-dimension draft with a source per claim, an `[ASSUMPTION]` per inference
the client could not judge, and the frontier list for the grill.

- No feature ideation, no document writing, and no invented facts.
- No technical question before the user and the situation are clear.
- No dimension filled silently: every entry is evidence, a client answer, or a
  tagged assumption.
