# OSP Repeat

## Purpose

Prove the agent and client mean the same thing before any document is
written. The repeat restates; it opens no new questions.

## When / When not

Step 3 of problem definition, after the grill and before `osp-prd` /
`osp-spec`; again whenever the client says the restatement is wrong. Not for
new questions, decisions, or acceptance criteria.

## Template

One page, in this order:

1. **The problem in one sentence** — who, in what situation, pays what cost.
2. **Product highlights** — goal, users, scope (in / out), non-goals, success
   signal.
3. **Technical highlights** — external entities and integrations, domain and
   implementation route, object/interface boundaries, data and lifecycle,
   quality constraints. After each line add one plain-language "This means…"
   sentence ("data stays on this machine → a new computer starts empty;
   confirm that is acceptable").
4. **A real usage scenario** — a named protagonist in a concrete situation.
5. **Assumptions and open questions** — what was assumed because the client
   may not judge it; what still needs a decision.
6. **The confirmation question** — "Does this match what you need?" with
   three choices: matches / partly wrong (name the item) / wrong (back to
   the grill).

## Scenario rules

- Name the protagonist and trigger; three to six steps with what the system
  does and the result the person sees.
- Add one boundary or failure scene: offline, two people at once, a lost
  connection, a wrong input.
- UI-bearing request: show the main UI path as the person sees it, with
  screen or state names, and include one visible failure state.
- Show a quality constraint through the scene, not as a bare number.
- No invented detail; an unknown is an `[ASSUMPTION]` in part 5.

## Confirmation loop

- **Matches**: record in `note.md`, mark confirmed in
  `problem-definition.md`, then write the PRD (T-large) and the Spec.
- **Partly wrong**: the named item enters the next grill round; keep the rest
  of the picture.
- **Wrong**: back to the grill, named gap as the first question.

## Rules and output

- Restate only, in the client's own words; gloss terms the client would not
  use. One page; product and technical highlights carry equal weight.
- Output: the confirmed statement in `problem-definition.md`, the
  confirmation (who, when, which choice) in `note.md`, confirmed paths handed
  to `osp-prd` and `osp-spec`.
- No durable document before confirmation; no new question or scope; no
  technical dump without plain-language consequences.