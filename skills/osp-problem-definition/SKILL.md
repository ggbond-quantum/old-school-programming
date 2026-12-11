---
name: osp-problem-definition
description: '[Requirements & product] Define the problem before a PRD or Spec: Socratic problem-space exploration, grill rounds, brainstorming and ideation, deep recon (market, competitor, technical, user-voice), and critique methods such as pre-mortem, inversion, five whys, constraint removal, stakeholder rotation, and red team. Use when the user asks to define or reframe a problem, brainstorm, research a decision, or pressure-test a PRD, Spec, plan, or decision. Hands a confirmed definition to the PRD.'
---

# OSP Problem Definition

## Overview

This skill is the principles and orchestration layer for the Feature
problem-definition stage. It does not re-implement the five tools it uses:

- `osp-advanced-elicitation` — the direct Socratic pass.
- `osp-brainstorming` — divergent problem framing when the framing is ambiguous.
- `osp-deep-recon` — evidence for a codebase, technical, or domain gap.
- `osp-grill` — bounded frontier questioning with the client.
- `osp-product-brief` — consume the confirmed definition and write the PRD.

The PM owns the product problem and the living PRD. The PM also owns
requirement precision, the grill, and the Spec. The T-small mode is a compressed
path that skips the PRD work.

## Principles

1. Problem before solution.
2. Evidence before assumption.
3. The client owns the decisions; the agent owns question quality.
4. One stage, one working note, one problem-definition draft.
5. Right-size by tier; the method set is conditional, not ceremonial.
6. No silent assumptions; every open question has an owner.
7. Do not re-implement external capabilities; use the role preflight and
   `.osp/capabilities.md`.

## When / When not

Use at the start of a Feature (T-medium or T-large), at a new-project kickoff, or
when a request is too vague to specify. T-small uses the compressed
mode.

Do not use for bug reproduction, architecture decisions, algorithm protocols, or
pure fact lookup; route those to their own work types.

## Inputs

- The request, verbatim, and the work item `K<n>`.
- The tier and the Feature route.
- The project-level living PRD, TRD, ADRs, and `.osp/context/` digests.
- `.osp/capabilities.md`.
- `client_interaction` from `.osp/plan.md` (default `direct`).
- For a new project: explicit environment questions (language, libraries,
  target OS, deployment, performance/security/compliance). For an existing
  project: infer those from the repository and cite the evidence.

## Modes and stage table

| Step | Owner | Action | Output |
|---|---|---|---|
| 0 | route lead / pm (worker lead) | Bind `K<n>`, create `docs/research/<date>-<theme>/note.md` and `problem-definition.md`, read the context | Note directory |
| 1 | PM | Run `osp-advanced-elicitation` in direct `socratic` mode | Note + draft sections |
| 2 | PM | Conditionally run `osp-brainstorming` (problem-framing preset) and `osp-deep-recon` (codebase / technical / domain) | Note, optional `recon.md` |
| 3 | pm (worker lead, both modes) | `osp-grill`: at least one round, repeat until the eight-category census closes; PM presents its own round and relays a specialist's round verbatim; answers go to `note.md` / `grill.md`; pm updates the draft | Confirmed frontier + closed census |
| 4 | PM | Run `osp-product-brief` in `consume` mode; write the PRD `index.md`, `business.md`, and `features.md` entry | PRD commit |
| 5 | pm | Write the Spec (`osp-doc spec`) and run the done checklist | Spec commit |
| 6 | worker lead | Close the framing ticket, append the worklog, continue the route | State update |

- T-small: pm runs a compressed Socratic pass and at least one grill round (up
  to three), then writes the small Spec; the PRD step (Step 4) is skipped. The
  PRD changes only if the work touches product scope.
- T-medium: the step-4 PRD and step-5 Spec are the framing baseline. The
  architecture stage's document-convergence pass finalizes them in one pass; a
  design consequence is recorded in the change TRD until then.
- The client-facing card belongs to the PM worker lead in a delivery item (both
  modes); the PM presents its own round and relays a specialist's round
  verbatim (`proxy: true`). A decision item's card belongs to its decision
  lead. A subagent without a channel or the host Q&A tool returns the round to
  the route lead instead of asking in chat.
- The grill is the framing gate; there is no separate framing confirmation after
  it.
- `osp-product-brief` no longer runs its own Discovery; it consumes the
  confirmed problem definition and records gaps as open questions.

## Socratic ladder

The internal exploration covers eight categories:

1. **Problem definition and non-goals** — what it is, and what it is not.
2. **Evidence and impact** — how we know it is real, and what happens if we do
   nothing.
3. **Users and scenarios** — who feels it, when, and where.
4. **Goal and success signal** — what outcome we want, and how it is observed.
5. **Scope and affected modules** — what is in, what is out, and what it touches.
6. **Environment and constraints** — language, libraries, operating system,
   deployment, performance, security, compliance.
7. **Alternatives and prior attempts** — what was tried, and why it was not
   enough.
8. **Assumptions and risks** — what must be true, and what would falsify it.

The agent answers what the files and the codebase can answer. Only the
unresolved frontier goes to `osp-grill`, filtered by:

- the answer changes the problem definition, scope, or acceptance;
- the file or codebase cannot answer it;
- the client can answer it.

## Method selection by tier

| Tier | Socratic | Brainstorming | Deep recon | Grill rounds |
|---|---|---|---|---|
| T-small | Yes | Only if the framing is ambiguous | Only if evidence is missing | At least 1; up to 3 |
| T-medium | Yes | If the framing is ambiguous or multiple directions exist | Targeted (affected modules; technical/domain as needed) | At least 1; up to 5 |
| T-large | Yes | Yes | Full codebase + technical/domain | At least 1; up to 10 |

- Brainstorming is for a problem-framing fork, not for generating features.
- Deep recon is for an evidence gap, a new project, or a codebase/technical/
  domain claim; never fabricate evidence.
- The grill caps are ceilings; the floor is one round, and the stop condition is
  the closed census plus the client-confirmed problem statement.

## Working note

```
docs/research/<date>-<theme>/
  note.md                  # append-only process log
  problem-definition.md    # the living structured draft
  grill.md                 # optional: answer tables when they outgrow note.md
  recon.md                 # optional: deep-recon evidence digest
```

`docs/research/` is gitignored. The durable output is the PRD and the Spec; the
note is process memory, not a deliverable. `note.md` is append-only;
`problem-definition.md` is updated in place.

## Done checklist

- [ ] A one-sentence problem statement: who, in what situation, with what cost
      or friction.
- [ ] Current alternatives and why they are insufficient.
- [ ] Goals and non-goals.
- [ ] Scope boundaries: in / out, affected users and modules.
- [ ] Environment and constraints (explicit for a new project; inferred with
      evidence for an existing one).
- [ ] Evidence: codebase claims carry `file:line`; external claims carry a
      source; unverified items are open questions.
- [ ] Success signals / acceptance themes (detailed criteria go to the Spec).
- [ ] Open questions with owners, and client confirmation of the problem
      statement.
- [ ] At least one grill round is recorded (or a parent framing is inherited
      with `D<n>`); the eight-category census is closed; no blank, `assumed`, or
      `unknown` row remains.

## Failure and stop rules

- Out of scope → re-triage and route to the correct work type or external skill.
- Evidence gap → `osp-deep-recon`; mark unverified claims as open questions,
  never as facts.
- Client silence → blocking questions keep the stage `blocked`; reversible
  sub-questions may proceed with a recorded assumption.
- Tier cap reached with a blocking frontier → stage `blocked` with the remaining
  frontier recorded; never fake done.
- The client wants to skip the grill → record the request as a risk, keep the
  stage `blocked`, and present the minimum confirmation round; never write the
  Spec on a promise to ask later.
- A client answer conflicts with a file or codebase fact → verify with the file,
  code, or deep recon before accepting; record the conflict.
- The working directory already exists → resume it instead of creating a
  duplicate.

## Boundaries

- The PM does not write code or architecture decisions.
- A T-medium framing PRD/Spec is a baseline, not a freeze; the architecture
  stage's convergence pass owns the final sync.
- No more than four questions per grill round; no question without options and a
  recommendation.
- No Handoff section; external routing belongs to the role preflight and
  `.osp/capabilities.md`.
- No invented evidence, personas, market facts, or user quotes.
- No durable document is written before the framing answer is recorded.

## References

- `osp-advanced-elicitation` — direct Socratic mode.
- `osp-brainstorming` — problem-framing preset and shared note.
- `osp-deep-recon` — codebase / technical / domain evidence.
- `osp-grill` — bounded frontier questioning.
- `osp-product-brief` — consume the confirmed definition and write the PRD.
- `osp-doc` — write the Spec.

## Merged references (K103)

| Mode | Reference | Absorbed from |
|---|---|---|
| grill | `references/osp-grill.md` | `osp-grill` |
| brainstorming | `references/osp-brainstorming.md` | `osp-brainstorming` |
| deep-recon | `references/osp-deep-recon.md` | `osp-deep-recon` |
| advanced-elicitation | `references/osp-advanced-elicitation.md` | `osp-advanced-elicitation` |
