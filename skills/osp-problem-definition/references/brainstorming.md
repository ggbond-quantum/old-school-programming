# OSP Brainstorming

## Purpose

Build the complete picture before any question reaches the client: fill what
the request and repository answer, ask only the rest, in plain language.

## When / When not

Step 1 of problem definition, a new-project kickoff, or a request too vague
to specify. Not for feature options, bugs, architecture, or fact lookup.

## The six dimensions

| Dimension | Ask the client (plain language) | Infer first | Record |
|---|---|---|---|
| External entities | Who uses it? In what situation? How do they cope today? Which step hurts most? | Roles, triggers, frequency, current workaround and its cost | Users, scenarios, alternatives, the pain |
| Domain and route | Which industry or business? Any rules or standards? Phone, web, desktop, or background? | Domain rules, candidate capabilities, language and stack (a default for a new project; the repository for an existing one) | Domain constraints, implementation route, `[ASSUMPTION]` where unknown |
| Objects and contracts | What "things" live in the system? How do they interact? Must it connect to payments, messages, hardware, or another system? | Entities, boundaries, integrations, protocols | Object list, boundaries, external interfaces |
| Data | What must be stored? For how long? Who may see it? What if it is lost? Offline or several devices? | Data classes, storage location, retention, sensitivity, backup | Data list, lifecycle, storage and access |
| Quality constraints | How many users at once? How slow is too slow? May it stop on failure? Privacy/compliance? Which devices? How would you know it broke? | Performance, security, reliability, scalability, cost, compatibility, observability, each as one testable sentence | One target and one evidence per constraint |
| Acceptance and tests | What counts as success? Three most typical situations? What counts as failure? | Acceptance themes, three to five test scenarios (normal, edge, failure) | Acceptance themes, scenarios, evidence |

A UI-bearing request fills the same six dimensions and adds the UI design
frontier (`ui-design.md`); UI details live inside these dimensions, never as a
separate process.

## Non-technical rules

1. Person and situation first; gloss every term at first use.
2. A technical choice: two or three options, one recommendation, one sentence
   of cost. "I do not know" → take the recommendation, tag `[ASSUMPTION]`;
   do not ask twice.
3. Parameters as consequences: not "QPS 1000" but "1,000 people click at once
   and the page answers within two seconds".
4. At most four questions per exchange, one dimension at a time.
5. Existing project: read the repository first, cite `file:line`; ask only
   about gaps or conflicts.
6. Never ask the client to pick a language or algorithm; propose a default
   and the consequence of changing it later.

## Procedure

1. Read the request, living PRD, repository, and `.osp/capabilities.md`.
2. Fill the six dimensions internally; mark each: evidence, needs the
   client, or `N/A` with a reason.
3. Ask the "needs the client" items with a recommendation; record answers,
   evidence, assumptions in `problem-definition.md`; append the exchange to
   `note.md`; hand remaining items to the grill.

Tiers: T-small compresses to who/situation, success signal, scope, and the
one constraint that matters, inferring the rest with `[ASSUMPTION]`;
T-medium/T-large walk all six; T-large also checks integration, data
governance, and compliance explicitly.

## Output and boundaries

A six-dimension draft with a source per claim, an `[ASSUMPTION]` per
unjudgeable inference, and the frontier list for the grill. No feature
ideation, document writing, or invented facts; no technical question before
the user and situation are clear.