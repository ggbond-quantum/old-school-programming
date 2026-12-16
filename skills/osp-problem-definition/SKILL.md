---
name: osp-problem-definition
description: '[Requirements & product] Define the problem first: brainstorm the six dimensions, grill the open frontier with at most four questions per round, and repeat the confirmed picture back to the user. Not for bug reproduction, architecture decisions, or algorithm protocols.'
---

# OSP Problem Definition

Turn a vague request into a confirmed problem statement before any durable document is written.

## Trigger

- A new Feature, a new project, or a request too vague to specify.
- Not for bug reproduction, architecture decisions, algorithm protocols, or fact lookup.

## Procedure

1. Three steps, in order: brainstorm the picture, grill the open frontier, repeat the confirmed picture back to the user.

| Step | Owner | Action | Output |
|---|---|---|---|
| 0 | route lead / pm | Bind `K<n>`, create `docs/research/<date>-<theme>/note.md` and `problem-definition.md`, read the request and the project context | Note directory |
| 1 | PM | `osp-brainstorming`: fill the six dimensions from the request and the repository, then confirm the gaps with the user | Six-dimension draft |
| 2 | PM | `osp-grill`: ask the remaining frontier, at most four questions per round, each with a recommendation | Answers in `note.md` / `grill.md` |
| 3 | PM | `osp-repeat`: restate the complete picture with one real usage scenario and ask the user to confirm | Confirmed problem statement |
| 4 | PM | `osp-prd`; start `osp-trd` when the six dimensions show a major technical-route change; then `osp-spec`; open questions keep their owners | PRD + TRD + Spec commit |

2. Inputs: the request, verbatim, and the work item `K<n>`; the living PRD overview and phase document, ADRs, and `.osp/context/`; the repository, inferring the technical dimensions from code and citing `file:line` and asking only where the evidence is missing or conflicts; `.osp/capabilities.md` for external capabilities.
3. Tier rules: T-small uses a compressed brainstorm (the four user-facing dimensions) and the grill; the PRD step is skipped and the small Spec is the requirement artifact. T-medium: the PRD phase and the Spec are the framing baseline; the architecture stage's convergence pass finalizes them once.
4. The repeat is the framing gate. No separate framing ticket follows it, and no durable document is written before the client confirms.
5. Tier caps: grill rounds T-small 1–3, T-medium 1–5, T-large 1–10, at most four questions per round; brainstorming is compressed for T-small and walks all six dimensions otherwise. The cap is a ceiling: stop as soon as the frontier is empty. A cap reached with a blocking open question keeps the stage `blocked`; never fake done.
6. Working note layout: `docs/research/<date>-<theme>/note.md` is the append-only process log; `problem-definition.md` is the living six-dimension draft updated in place; `grill.md` is optional for answer tables when they outgrow `note.md`. `docs/research/` is gitignored. The durable output is the PRD and the Spec; the note is process memory, not a deliverable.
7. Done checklist: the six dimensions are filled or explicitly marked `N/A` with a reason; every inference the user could not judge is tagged `[ASSUMPTION]` with a revisit condition; every open question has an owner and no blank or `unknown` row remains; at least one grill round is recorded with every question carrying a recommendation; the repeat was presented and the client confirmed it; the confirmed statement names the problem, the users, the scope, the success signal, and the technical constraints in plain language.
8. Failure rules: out of scope -> re-triage and route to the correct work type; a missing fact is an open question and never presented as evidence; client silence on a blocking question keeps the stage `blocked`; the client wanting to skip the grill gets the risk recorded and the minimum confirmation round, and documents are never written on a promise to ask later; a client answer conflicting with the code gets the code verified, the conflict recorded, and the difference grilled; a tier cap reached with an open frontier keeps the stage `blocked` with the frontier recorded.
9. Steps 1–3 are owned by `osp-brainstorming`, `osp-grill`, and `osp-repeat`; step 4 hands the confirmed statement to `osp-prd` and `osp-spec`.

## Recipes

| Recipe | Read when |
|---|---|
| `references/brainstorming.md` | Step 1: the six dimensions, non-technical rules, and tier behavior |
| `references/grill.md` | Step 2: question sources, round format, tier caps, and failure rules |
| `references/repeat.md` | Step 3: template, scenario rules, and the confirmation loop |

## Gates

- Shared stage, evidence, review, and commit gates: `../osp-workflow/protocol.md`.
- Framing gate: the repeat is confirmed by the client; no durable document is written before confirmation and no separate framing ticket follows it.
- Done gate: the done checklist in Procedure is complete.
- Document-system contract: `../osp-workflow/doc-system.md`.

## Stop

- Out of scope: re-triage and route to the correct work type.
- A missing fact is an open question; never present a guess as evidence.
- Client silence on a blocking question or a tier cap reached with an open frontier keeps the stage `blocked`.
- The client wants to skip the grill: record the risk and present the minimum confirmation round; never write documents on a promise to ask later.
- A client answer conflicts with the code: verify the code, record the conflict, and grill the difference.
- No code, architecture, or algorithm decision; those are their own work types.
- No durable document before the repeat is confirmed.
- No question the repository can already answer.
- No invented evidence, personas, market facts, or user quotes.
- Never self-accept.
