---
id: spec-2026-12-02-problem-definition-stage-design
type: spec
work_item: K45
status: satisfied
supersedes: null
owner: r-analyst
created: 2026-12-02
---

# Spec: Problem Definition Stage — PM + r-analyst Design

> Amended 2026-12-10 by [K97 Spec](2026-12-10-grill-minimum.md): the grill has a
> one-round floor, an eight-category census, and no client-skip waiver; T-small
> no longer skips the framing role.

- Date: 2026-12-02
- Status: satisfied
- traces_to: ADR [Feature route structure](../adr/2026-12-02-feature-route-structure.md); TRD [02](../sad/06_runtime_view.md) / [03](../sad/06_runtime_view.md); Feature routes
- Tech refs: `skills/osp-problem-definition/`, `skills/osp-grill/`, `skills/osp-attention/`, `skills/osp-workflow/routes/feature-agile.md`, `skills/osp-workflow/routes/feature-architecture.md`

## Background

The Feature route starts with problem definition: the PM and the requirement analyst turn a request into a confirmed problem statement before the PRD and the Spec are finalized. The current route names the stages, but there is no shared playbook for the stage. The existing skills cover pieces — Socratic critique (`osp-advanced-elicitation`), divergent ideation (`osp-brainstorming`), evidence research (`osp-deep-recon`), and the product brief (`osp-product-brief`) — but not the sequence, the bounded grilling, or the attention accounting.

This design defines:

- `osp-problem-definition`: the principles and orchestration for the stage.
- `osp-grill`: bounded frontier questioning; one round is one framing ticket and one attention touch; at most four questions per round.
- Minimal seams in the four existing skills.
- Removal of the eight `## Handoff` sections.
- The attention-contract changes: a framing ticket with a `questions` array, a `framing` ticket type, and a per-tier touch budget.

All skill text is English.

## Decision summary

| # | Decision | Rationale |
|---|---|---|
| 1 | One shared `osp-problem-definition` skill; five tools: `osp-advanced-elicitation`, `osp-brainstorming`, `osp-deep-recon`, `osp-grill`, `osp-product-brief` | One stage, one playbook; no duplicate implementations |
| 2 | PM owns Step 1/2/4; r-analyst owns Step 3/5; AM owns Step 0/6 | Matches the current role contracts and the Feature route |
| 3 | One shared working directory: `docs/research/<date>-<theme>/` with `note.md`, `problem-definition.md`, optional `grill.md` / `recon.md` | One process memory, one draft, no fragmentation |
| 4 | Eight-category Socratic ladder, run internally; only the unresolved frontier goes to `osp-grill` | Honors the Socratic method without turning it into an interrogation |
| 5 | `osp-grill`: one round = one framing ticket = one touch; at most 4 questions per round; tier caps T-small 3, T-medium 5, T-large 10; the next round supersedes the previous | Fits the host Q&A box and the attention contract |
| 6 | The framing ticket gets a `questions` array; add a `framing` ticket type | One ticket can hold a 1–4 question round without violating the ticket schema |
| 7 | Feature touch budget: T-small 1–3 / 0 / 1 / 1 = 3–5; T-medium 1–5 / 0–2 / 1 / 1 = 3–9; T-large 1–10 / 0–2 / 1 / 1 = 3–14; caps are ceilings, stop on the done checklist, over-budget triggers a retrospective | Honest attention accounting for multi-round grilling |
| 8 | `osp-grill` is both orchestrated and standalone; use the host's structured Q&A box when available, otherwise numbered chat options; no agent-specific naming | Reusable across hosts; text fallback keeps the zero-dependency rule |
| 9 | Delete the eight `## Handoff` sections; rely on the role preflight and `.osp/capabilities.md`; keep the stage handoff in `osp-workflow/protocol.md` and rename it `## Stage handoff` | Removes repeated external-routing boilerplate without losing capability routing |
| 10 | All skill files are written in English | Project convention and user requirement |

## Working note layout

```
docs/research/<date>-<theme>/
  note.md                  # append-only process log: context, Socratic, brainstorm, recon, grill rounds
  problem-definition.md    # the living structured draft
  grill.md                 # optional: answer tables when they outgrow note.md
  recon.md                 # optional: deep-recon evidence digest
```

- `docs/research/` is gitignored. The durable output is the PRD and the Spec; the note is process memory, not a deliverable.
- `note.md` is append-only; `problem-definition.md` is updated in place.
- The AM or the r-analyst creates the directory at Step 0 and records the path in the worklog.

## `osp-problem-definition`

### Front-matter

```
---
name: osp-problem-definition
description: 'Define the problem before a PRD or Spec. Run a Socratic problem-space exploration, conditionally call brainstorming and deep-recon, grill the remaining frontier with osp-grill, then hand a confirmed problem definition to osp-product-brief and the Spec. PM and r-analyst modes; T-small compressed mode.'
---
```

### Overview

`osp-problem-definition` is the principles and orchestration layer for the Feature problem-definition stage. It does not re-implement the five tools; it decides when each runs, who owns the step, what artifact lands, and when the stage is done. The PM mode owns the product problem and the living PRD; the r-analyst mode owns requirement precision, the grill, and the Spec. The T-small mode is a compressed r-analyst path with no PM.

### Principles

1. Problem before solution.
2. Evidence before assumption.
3. The client owns the decisions; the agent owns question quality.
4. One stage, one working note, one problem-definition draft.
5. Right-size by tier; the method set is conditional, not ceremonial.
6. No silent assumptions; every open question has an owner.
7. Do not re-implement external capabilities; use the role preflight and `.osp/capabilities.md`.

### When / When not

Use at the start of a Feature (T-medium or T-large), at a new-project kickoff, or when a request is too vague to specify. T-small uses the compressed r-analyst mode. Do not use for bug reproduction, architecture decisions, algorithm protocols, or pure fact lookup; route those to their own work types.

### Inputs

- The request, verbatim, and the work item `K<n>`.
- The tier and the Feature route.
- The project-level living PRD, TRD, ADRs, and `.osp/context/` digests.
- `.osp/capabilities.md`.
- For a new project: explicit environment questions (language, libraries, target OS, deployment, performance/security/compliance). For an existing project: infer those from the repository and cite the evidence.

### Modes and stage table

| Step | Owner | Action | Output |
|---|---|---|---|
| 0 | AM / r-analyst | Bind `K<n>`, create `docs/research/<date>-<theme>/note.md` and `problem-definition.md`, read the context | Note directory |
| 1 | PM | Run `osp-advanced-elicitation` in direct `socratic` mode (the eight-category ladder) | Note + draft sections |
| 2 | PM | Conditionally run `osp-brainstorming` (problem-framing preset) and `osp-deep-recon` (codebase / technical / domain) | Note, optional `recon.md` |
| 3 | r-analyst | Run `osp-grill` rounds; log answers to `note.md` / `grill.md`; update the draft | Confirmed frontier |
| 4 | PM | Run `osp-product-brief` in `consume` mode; write the PRD `index.md`, `business.md`, and `features.md` entry | PRD commit |
| 5 | r-analyst | Write the Spec (`osp-doc spec`) and run the done checklist | Spec commit |
| 6 | AM | Close the framing ticket, append the worklog, continue the route | State update |

- T-small: the r-analyst runs a compressed Socratic pass and up to three grill rounds, then writes the small Spec; the PM and Step 4 (`osp-product-brief`) are skipped. The PRD changes only if the work touches product scope.
- The grill is the framing gate; there is no separate framing confirmation after it.
- `osp-product-brief` no longer runs its own Discovery; it consumes the confirmed problem definition and records gaps as open questions.

### Socratic ladder

The internal exploration covers eight categories:

1. **Problem definition and non-goals** — what it is, and what it is not.
2. **Evidence and impact** — how we know it is real, and what happens if we do nothing.
3. **Users and scenarios** — who feels it, when, and where.
4. **Goal and success signal** — what outcome we want, and how it is observed.
5. **Scope and affected modules** — what is in, what is out, and what it touches.
6. **Environment and constraints** — language, libraries, operating system, deployment, performance, security, compliance.
7. **Alternatives and prior attempts** — what was tried, and why it was not enough.
8. **Assumptions and risks** — what must be true, and what would falsify it.

The agent answers what the files and the codebase can answer. Only the unresolved frontier goes to `osp-grill`, filtered by: (a) the answer changes the problem definition, scope, or acceptance; (b) the file or codebase cannot answer it; (c) the client can answer it.

### Method selection by tier

| Tier | Socratic | Brainstorming | Deep recon | Grill rounds |
|---|---|---|---|---|
| T-small | Yes | Only if the framing is ambiguous | Only if evidence is missing | Up to 3 |
| T-medium | Yes | If the framing is ambiguous or multiple directions exist | Targeted (affected modules; technical/domain as needed) | Up to 5 |
| T-large | Yes | Yes | Full codebase + technical/domain | Up to 10 |

- Brainstorming is for a problem-framing fork, not for generating features.
- Deep recon is for an evidence gap, a new project, or a codebase/technical/domain claim; never fabricate evidence.
- The grill caps are ceilings, not targets; the stop condition is the done checklist.

### Done checklist

- A one-sentence problem statement: who, in what situation, with what cost or friction.
- Current alternatives and why they are insufficient.
- Goals and non-goals.
- Scope boundaries: in / out, affected users and modules.
- Environment and constraints: language, libraries, OS, deployment, performance, security, compliance (explicit for a new project; inferred with evidence for an existing one).
- Evidence: codebase claims carry `file:line`; external claims carry a source; unverified items are open questions.
- Success signals / acceptance themes (not detailed criteria; those go to the Spec).
- Open questions with owners, and client confirmation of the problem statement.

### Failure and stop rules

- Out of scope → re-triage and route to the correct work type or external skill.
- Evidence gap → `osp-deep-recon`; mark unverified claims as open questions, never as facts.
- Client silence → blocking questions keep the stage `blocked`; reversible sub-questions may proceed with a recorded assumption.
- Tier cap reached with a blocking frontier → stage `blocked` with the remaining frontier recorded; never fake done.
- A client answer conflicts with a file or codebase fact → verify with the file, code, or deep recon before accepting; record the conflict.
- The working directory already exists → resume it instead of creating a duplicate.

### Boundaries

- The PM mode does not write the Spec, code, or architecture decisions; the r-analyst mode does not write the PRD.
- No more than four questions per grill round; no question without options and a recommendation.
- No Handoff section; external routing belongs to the role preflight and `.osp/capabilities.md`.
- No invented evidence, personas, market facts, or user quotes.
- No durable document is written before the framing answer is recorded.

### References

- `osp-advanced-elicitation` — direct Socratic mode.
- `osp-brainstorming` — problem-framing preset and shared note.
- `osp-deep-recon` — codebase / technical / domain evidence.
- `osp-grill` — bounded frontier questioning.
- `osp-product-brief` — consume the confirmed definition and write the PRD.
- `osp-doc` — write the Spec.

## `osp-grill`

### Front-matter

```
---
name: osp-grill
description: 'Bounded frontier questioning for problem definition. Print each round''s questions and options in chat, use the host structured Q&A box (up to four questions), log the answers to the shared note, and update the problem-definition draft. One round is one framing ticket and one attention touch; stop on the done checklist, not on the cap.'
---
```

### Overview and invariants

- One round = one framing ticket = one attention touch.
- At most one open framing ticket at a time; the next round supersedes the previous.
- At most four questions per round; the tier caps are T-small 3, T-medium 5, T-large 10.
- The client owns the decisions; the agent owns question selection, options, recommendations, and logging.
- `osp-grill` writes the note and the draft, never the PRD or the Spec.

### When / When not

Use from `osp-problem-definition` Step 3, or standalone when a request has an unresolved frontier. Not for fact lookup (`osp-deep-recon`), open-ended ideation (`osp-brainstorming`), or architecture/implementation decisions (route to the architect/engineer).

### Inputs

- `K<n>`, tier, the shared note directory, the problem-definition draft, prior answers, and evidence.
- The unresolved frontier from the Socratic ladder and the three filters.

### Frontier selection

- Keep only questions where: (a) the answer changes the problem definition, scope, or acceptance; (b) the file or codebase cannot answer it; (c) the client can answer it.
- Drop nice-to-know questions, questions already answered by a file, and architecture/implementation questions.
- Order by blocking → impact → dependency.
- Ask 1–4 questions per round; prefer 3; never pad to four.

### Question format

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
- Options: two to four labels with consequences; the recommended option first and marked `(Recommended)`.
- The `Other` option is provided by the host; do not add it to the option list.
- Default single-select; `multiSelect` only when the question is genuinely multi-valued.
- If the host has no structured Q&A box, fall back to numbered chat options (`1A`, `1B`).
- Every question has exactly one recommendation. If the agent cannot recommend, the question is not ready for the card; return to exploration.

### Round lifecycle

```
draft -> round_open(D<n>) -> answered -> evaluated
                                      |-> next_round (supersede D<n>)
                                      |-> done
                                      |-> blocked (open questions)
```

- Each round opens one framing ticket `D<n>` with the `questions` array.
- The next round supersedes the previous ticket; never leave more than one open framing ticket.
- Record the answers in `note.md` or `grill.md` before updating the problem-definition draft.
- `Other`: record the free text; if it changes a load-bearing assumption and the tier cap allows, ask one targeted follow-up in the next round; if it conflicts with a file fact, verify before accepting.
- Unanswered questions become open questions with an owner; if they block the definition, the stage is `blocked`, never silently assumed.
- Silence: the framing gate is mandatory; reversible sub-questions may proceed with a recorded assumption; blocking questions keep the stage `blocked`.

### Answer table

Use `note.md` or `grill.md`:

```
| Q | Question | Options | Answer | Answer type | Rationale | Effect | Follow-up |
```

### Tier caps and stop

- T-small: up to 3 rounds; T-medium: up to 5; T-large: up to 10.
- Each round: at most 4 questions.
- Stop when the done checklist is satisfied, no new blocking frontier exists, the client says enough, or the cap is reached.
- If the cap is reached with a blocking frontier, mark the stage `blocked` and record the remaining frontier.

### Output and evidence

- Appended `note.md` / `grill.md`, updated `problem-definition.md`, open questions, and the touch count.
- No durable document, no Handoff section; return to `osp-problem-definition`.
- Evidence: each round has a ticket, each answer is logged, and the draft reflects the answer.

### Boundaries

- No more than four questions per round; no general interview.
- No answering for the client; no silent assumptions.
- No architecture or implementation decisions; route them.
- No independent attention ticket per question; the round is one framing ticket.
- No PRD or Spec writing.

## Changes to existing skills

### `osp-advanced-elicitation`

Add a direct `socratic` mode that skips the method menu, runs the eight-category ladder against the request and the files, and appends the question/assumption list to the shared note. Keep the existing menu and method bank unchanged.

### `osp-brainstorming`

Add an optional shared-note path and a `problem framing` preset: first principles, question storming, reverse brainstorming, and pre-mortem. Keep the existing stance and technique flow. If no note path is passed, keep its own session log.

### `osp-deep-recon`

Add an optional shared-note path; support the `codebase` intent and the `technical` / `domain` types; return a digest section for the shared note while keeping the claims ledger. Do not duplicate the evidence log.

### `osp-product-brief`

Add a `consume` mode: skip the Discovery interview, read `problem-definition.md` and `note.md`, fill `index.md` and `business.md` (and the `features.md` entry when the PM owns it), and record gaps as open questions. It must not start a second interview.

### Handoff removal

Delete the entire `## Handoff` section from:

- `skills/osp-ux/SKILL.md`
- `skills/osp-product-brief/SKILL.md`
- `skills/osp-prd/SKILL.md`
- `skills/osp-deep-recon/SKILL.md`
- `skills/osp-code-review/SKILL.md`
- `skills/osp-brainstorming/SKILL.md`
- `skills/osp-architecture/SKILL.md`
- `skills/osp-qa-generate-e2e-tests/SKILL.md`

External capability routing stays in the role preflight and `.osp/capabilities.md`. Keep the stage handoff in `skills/osp-workflow/protocol.md` and rename the heading to `## Stage handoff`.

## Attention contract integration

### Framing ticket schema

Add a `questions` array to the attention ticket:

```json
{
  "id": "D12",
  "item": "K45",
  "type": "framing",
  "human_required": true,
  "reversibility": "two-way",
  "question": "Problem definition round 1",
  "questions": [
    {
      "id": "Q1",
      "question": "Which user segment is primary?",
      "options": [
        {"label": "Solo builders", "consequence": "..."},
        {"label": "Small teams", "consequence": "..."}
      ],
      "recommendation": "Solo builders",
      "blocking": true
    }
  ],
  "recommendation": "Answer the blocking questions first",
  "why": "The problem definition depends on the segment",
  "evidence": "docs/research/.../problem-definition.md",
  "blast_radius": "Scope and acceptance criteria",
  "deadline": "2026-12-03T18:00:00+08:00",
  "default_action": "block",
  "requester": "r-analyst",
  "channel": "chat",
  "status": "open"
}
```

- One framing ticket per round; the next round supersedes the previous.
- `human_required=true` for the framing gate; the default action is `block`.
- If any question is blocking, the stage stays `blocked`; reversible sub-questions may proceed with an assumption.

### Framing ticket type

Add `framing` to the ticket type list: `product / architecture / algorithm / acceptance / merge / risk / scope / framing`.

### Touch budget

| Tier | Framing | Decision | Merge | Accept | Total |
|---|---|---|---|---|---|
| T-small | 1–3 | 0 | 1 | 1 | 3–5 |
| T-medium | 1–5 | 0–2 | 1 | 1 | 3–9 |
| T-large | 1–10 | 0–2 | 1 | 1 | 3–14 |

- A framing round is one touch.
- The caps are ceilings, not targets; the stage stops when the done checklist is satisfied.
- Over budget triggers a retrospective; it is not silently absorbed.

### Coordination with Phase 4

Phase 4 (K44) owns the global attention ledger and also edits `osp-attention` and TRD 03. Apply this schema change after Phase 4 or as a small additive patch; do not overwrite its ledger work. The `questions` array and the `framing` type are additive fields; the ledger only stores scheduling metadata.

## End-to-end flows

### T-small

r-analyst creates the note, runs the compressed Socratic pass, grills up to three rounds, writes the small Spec, and closes the framing ticket. The PM and `osp-product-brief` are skipped unless the work touches product scope.

### T-medium

PM runs the Socratic pass and targeted brainstorming/deep recon, drafts the problem definition, and hands it to the r-analyst. The r-analyst grills up to five rounds; the PM then writes the PRD, and the r-analyst writes the Spec.

### T-large

PM runs the full Socratic pass plus brainstorming and deep recon (codebase / technical / domain). The r-analyst grills up to ten rounds. The confirmed definition feeds the parent Spec and the architecture lane; child Features inherit it.

## Failure modes and open questions

- The client wants to skip the grill → the framing gate is mandatory; record the skip request as a risk and keep the stage `blocked` until confirmed.
- The request is actually a bug / architecture / algorithm item → re-triage and route; do not force it through this stage.
- The note directory exists → resume it; never create a duplicate.
- The client answers in another language → record the answer in the client's language; the durable documents stay English.
- The structured Q&A box is unavailable → numbered chat fallback.
- The token budget is low → read the note just in time; the stage must survive a session restart from `note.md` and `problem-definition.md`.

## Implementation outline

- New: `skills/osp-problem-definition/SKILL.md`, `skills/osp-grill/SKILL.md` (English).
- Edit: `osp-advanced-elicitation`, `osp-brainstorming`, `osp-deep-recon`, `osp-product-brief` with the minimal seams above.
- Delete: the eight `## Handoff` sections; rename the `protocol.md` stage handoff.
- Update: `osp-attention` (questions array, framing type), TRD 02/03 (budget, schema), and the Feature route files to reference the new stage skill.
- Tests: skill front-matter/reference scan, docs index rebuild, and a dry-run of a T-small and T-medium flow; no runtime code is added.
- Commit split: (1) design spec; (2) problem-definition skill; (3) grill skill; (4) existing-skill seams + Handoff removal; (5) attention/TRD/route wiring.

## Design acceptance criteria

- [x] The `osp-problem-definition` and `osp-grill` structures are complete and unambiguous.
- [x] The PM / r-analyst / AM ownership and the Step 0–6 table are explicit.
- [x] The working-note layout and the done checklist are explicit.
- [x] The `osp-grill` card, round, ticket, and answer schemas are explicit.
- [x] The four existing-skill seams and the eight Handoff deletions are listed.
- [x] The attention schema, `framing` type, and per-tier touch budget are listed with the Phase 4 coordination note.
- [x] All skill text is English.
- [x] Out of scope and open questions are explicit.

## Implementation evidence

- Commits: `0035c04` (problem-definition + grill skills), `bcb9d11` (four seams + eight Handoff removals + routing test), `b49997d` (framing tickets + tiered touch budget), `af0b37f` (Feature routes + README wiring).
- Tests: `uv run pytest -q` -> 109 passed.
- Docs index: rebuilt and checked (93 entries).
- Handoff: eight sections removed; `protocol.md` now has `## Stage handoff`; no `## Handoff` remains.
- Skills: English; the two new skills have valid front-matter and no Handoff section.

## Out of scope

- Architecture design, debug, and document-writing procedures.
- Bug / Experiment / Architecture / Algorithm route details.
- Orca dispatch, the global attention ledger implementation, and the server/CLI.
- The actual implementation of the two skills (tracked by a follow-up Spec).
