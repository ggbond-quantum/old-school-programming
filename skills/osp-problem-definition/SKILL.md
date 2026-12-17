---
name: osp-problem-definition
description: '[Requirements & product] Define the problem first: brainstorm six dimensions and UI design details, grill the open frontier, and repeat the confirmed picture. Not for bugs, architecture, or algorithm protocols.'
---

# OSP Problem Definition

Turn a vague request into a confirmed problem statement before any durable
document is written.

## Trigger

- A new Feature, a new project, or a request too vague to specify.
- A UI-bearing request (user interface, game-engine operation, game-asset
  management, or 3D modeling) includes its UI design details in the same flow.
- Not for bug reproduction, architecture decisions, algorithm protocols, or
  fact lookup.

## Procedure

| Step | Owner | Action | Output |
|---|---|---|---|
| 0 | route lead / pm | Bind `K<n>`, create `docs/research/<date>-<theme>/note.md` and `problem-definition.md`, read the request and project context | Note directory |
| 1 | PM | `osp-brainstorming`: fill the six dimensions from the request and repository, confirm gaps with the user; UI-bearing requests add the UI design frontier | Six-dimension draft |
| 2 | PM | `osp-grill`: ask the remaining frontier, at most four questions per round, each with a recommendation; UI design questions share these rounds | Answers in `note.md` / `grill.md` |
| 3 | PM | `osp-repeat`: restate the picture with one real usage scenario; UI-bearing requests include the UI path and one failure state; the user confirms | Confirmed problem statement |
| 4 | PM | `osp-prd`; `osp-trd` when a major technical-route change shows; then `osp-spec`; UI-bearing Specs carry `## UI design`; open questions keep owners | PRD + TRD + Spec commit |

- Inputs: the request verbatim and `K<n>`; the living PRD, ADRs,
  `.osp/context/`, `.osp/capabilities.md`; the repository — infer technical
  dimensions from code, cite `file:line`, ask only about gaps or conflicts.
- Tiers: T-small uses a compressed brainstorm and the grill; the small Spec
  replaces the PRD. T-medium: the PRD phase and Spec are the framing
  baseline; the architecture stage's convergence pass finalizes them once.
- Grill caps: T-small 1–3 rounds, T-medium 1–5, T-large 1–10; four questions
  max per round. The cap is a ceiling: stop when the frontier is empty; a
  cap reached with a blocking question keeps the stage `blocked`.
- Note layout: `note.md` is the append-only process log;
  `problem-definition.md` is the living draft updated in place; `grill.md`
  is optional for answer tables. `docs/research/` is gitignored; the durable
  output is the PRD and Spec.
- Done checklist: six dimensions filled or `N/A` with a reason; every
  unjudgeable inference tagged `[ASSUMPTION]` with a revisit condition;
  every open question has an owner; at least one grill round recorded, every
  question with a recommendation; the repeat presented and confirmed; the
  statement names problem, users, scope, success signal, and technical
  constraints in plain language; UI-bearing requests confirm every UI design
  detail and record it in the Spec `## UI design`.

## Recipes

| Recipe | Read when |
|---|---|
| `references/brainstorming.md` | Step 1: six dimensions, non-technical rules, tier behavior |
| `references/grill.md` | Step 2: question sources, round format, caps, failure rules |
| `references/repeat.md` | Step 3: template, scenario rules, confirmation loop |
| `references/ui-design.md` | UI-bearing request: design-detail frontier, Spec section, evidence |

## Gates

- Shared stage, evidence, review, and commit gates: `../osp-workflow/protocol.md`.
- Framing gate: the repeat is the client's confirmation; no durable document
  before it and no separate framing ticket after it.
- Done gate: the done checklist in Procedure is complete.
- Document-system contract: `../osp-workflow/doc-system.md`.

## Stop

- Out of scope: re-triage to the correct work type.
- A missing fact is an open question, never evidence.
- Client silence on a blocking question, or a cap reached with an open
  frontier: stage `blocked`, frontier recorded.
- Client wants to skip the grill: record the risk, present the minimum
  confirmation round; never write documents on a promise to ask later.
- A client answer conflicts with the code: verify the code, record the
  conflict, grill the difference.
- No code, architecture, or algorithm decision; no question the repository
  can answer; no invented evidence, personas, market facts, or user quotes.
- No unconfirmed UI design detail in the Spec; UI design stays in the same
  rounds and tier caps, never a separate question channel.
- Never self-accept.