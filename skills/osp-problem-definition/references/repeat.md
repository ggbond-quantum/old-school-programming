# OSP Repeat

## Purpose

Prove that the agent and the client mean the same thing before any document is
written. The repeat restates; it does not open a new round of questions.

## When / When not

Use as step 3 of problem definition, after the grill and before `osp-prd` /
`osp-spec`; use it again whenever the client says the restatement is wrong.

Do not use it to ask a new question, make a design decision, or state acceptance
criteria; the grill and the Spec own those.

## Template

Write one page, in this order:

1. **The problem in one sentence** — who, in what situation, pays what cost.
2. **Product highlights** — goal, users, scope (in / out), non-goals, success
   signal.
3. **Technical highlights** — external entities and integrations, domain and
   implementation route, object/interface boundaries, data and lifecycle, quality
   constraints. After each line add one "This means…" sentence in plain
   language (for example: "data stays on this machine → a new computer starts
   empty; confirm that is acceptable").
4. **A real usage scenario** — a named protagonist in a concrete situation.
5. **Assumptions and open questions** — what was assumed because the client may
   not judge it, and what still needs a decision.
6. **The confirmation question** — "Does this match what you need?" with three
   choices: matches / partly wrong (name the item) / wrong (back to the grill).

## Scenario rules

- Name the protagonist and trigger; three to six steps with what the system does
  and the result the person sees.
- Add one boundary or failure scene: offline, two people at once, a lost
  connection, a wrong input.
- Show a quality constraint through the scene, not as a bare number.
- No invented detail; an unknown is an `[ASSUMPTION]` in part 5.

## Confirmation loop

- **Matches**: record it in `note.md`, mark the statement confirmed in
  `problem-definition.md`, then write the PRD (T-large) and the Spec.
- **Partly wrong**: take the named item into the next grill round; keep the rest
  of the picture, do not restart from zero.
- **Wrong**: return to the grill with the named gap as the round's first
  question.

## Rules and output

- No new question or scope; restate only, in the client's own words (gloss any
  term the client would not use).
- Keep it to one page; detail belongs in the PRD and the Spec. Product and
  technical highlights carry equal weight; a purely technical restatement fails
  a non-technical client.
- Output: the confirmed statement in `problem-definition.md`, the confirmation
  (who, when, which choice) in `note.md`, and the confirmed paths handed to
  `osp-prd` and `osp-spec`.

## Boundaries

- No durable document before the confirmation.
- No new question, no new scope, and no technical dump without plain-language
  consequences.
