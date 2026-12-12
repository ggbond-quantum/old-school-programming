# OSP Problem Definition

## Purpose

Turn a vague request into a confirmed problem statement before any durable
document is written. Three steps, in order: brainstorm the picture, grill the
open frontier, repeat the confirmed picture back to the user.

## Steps

| Step | Owner | Action | Output |
|---|---|---|---|
| 0 | route lead / pm | Bind `K<n>`, create `docs/research/<date>-<theme>/note.md` and `problem-definition.md`, read the request and the project context | Note directory |
| 1 | PM | `osp-brainstorming`: fill the six dimensions from the request and the repository, then confirm the gaps with the user | Six-dimension draft |
| 2 | PM | `osp-grill`: ask the remaining frontier, at most four questions per round, each with a recommendation | Answers in `note.md` / `grill.md` |
| 3 | PM | `osp-repeat`: restate the complete picture with one real usage scenario and ask the user to confirm | Confirmed problem statement |
| 4 | PM | `osp-prd`; start `osp-trd` when the six dimensions show a major technical-route change; then `osp-spec`; open questions keep their owners | PRD + TRD + Spec commit |

- T-small uses a compressed brainstorm (the four user-facing dimensions) and the
  grill; the PRD step is skipped, the small Spec is the requirement artifact.
- T-medium: the PRD phase and the Spec are the framing baseline; the
  architecture stage's convergence pass finalizes them once.
- The repeat is the framing gate. No separate framing ticket follows it, and no
  durable document is written before the client confirms.

## Tier caps

| Tier | Brainstorming | Grill rounds | Per round |
|---|---|---|---|
| T-small | Compressed | At least 1, up to 3 | At most 4 questions |
| T-medium | Full six dimensions | At least 1, up to 5 | At most 4 questions |
| T-large | Full six dimensions | At least 1, up to 10 | At most 4 questions |

The cap is a ceiling, not a target: stop as soon as the frontier is empty. A cap
reached with a blocking open question keeps the stage `blocked`; never fake done.

## Inputs

- The request, verbatim, and the work item `K<n>`.
- The living PRD overview and phase document, ADRs, and `.osp/context/`.
- The repository: for an existing project, infer the technical dimensions from
  code and cite `file:line`; ask only where the evidence is missing or conflicts.
- `.osp/capabilities.md` for external capabilities.

## Working note

```
docs/research/<date>-<theme>/
  note.md                  # append-only process log
  problem-definition.md    # the living six-dimension draft
  grill.md                 # optional: answer tables when they outgrow note.md
```

`docs/research/` is gitignored. The durable output is the PRD and the Spec; the
note is process memory, not a deliverable. `note.md` is append-only;
`problem-definition.md` is updated in place.

## Done checklist

- [ ] The six dimensions are filled or explicitly marked `N/A` with a reason.
- [ ] Every inference the user could not judge is tagged `[ASSUMPTION]` with a
      revisit condition.
- [ ] Every open question has an owner; no blank or `unknown` row remains.
- [ ] At least one grill round is recorded, with every question carrying a
      recommendation.
- [ ] The repeat was presented and the client confirmed it.
- [ ] The confirmed statement names the problem, the users, the scope, the
      success signal, and the technical constraints in plain language.

## Failure and stop rules

- Out of scope: re-triage and route to the correct work type.
- A missing fact: mark it an open question; never present a guess as evidence.
- Client silence on a blocking question: keep the stage `blocked`.
- The client wants to skip the grill: record the risk and present the minimum
  confirmation round; never write documents on a promise to ask later.
- A client answer conflicts with the code: verify the code, record the conflict,
  and grill the difference.
- The tier cap is reached with an open frontier: stage `blocked`, frontier
  recorded.

## Boundaries

- No code, architecture, or algorithm decision; those are their own work types.
- No durable document before the repeat is confirmed.
- No question the repository can already answer.
- No invented evidence, personas, market facts, or user quotes.

## References

- `osp-brainstorming` — step 1, the six-dimension pass.
- `osp-grill` — step 2, the bounded frontier.
- `osp-repeat` — step 3, the confirmation.
- `osp-prd` — the phased PRD after confirmation.
- `osp-spec` — the implementation spec.

## Merged references

| Step | Reference | Absorbed from |
|---|---|---|
| brainstorming | `references/osp-brainstorming.md` | `osp-brainstorming` |
| grill | `references/osp-grill.md` | `osp-grill` |
| repeat | `references/osp-repeat.md` | new in K114 |
