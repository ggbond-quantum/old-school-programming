---
name: osp-architecture
description: '[Design & refactoring] Review architecture diagrams (C4, UML, deployment, sequence, data, topology) against a 12-dimension rubric and return concrete improvements. Teaching review; stop when no diagram is provided. Not a decision workflow.'
---

# OSP Architecture

Review architecture diagrams against a 12-dimension rubric and return concrete improvements. Teaching review only.

## Trigger

- The client supplies one or more architecture diagrams and asks for a review.
- The architect role is invoked to critique a proposed architecture before it becomes a decision.
- Not a decision workflow, not a code change, and not a repository audit.

## Procedure

Review one or more architecture diagrams as a teaching exercise; the output is a dimension-by-dimension critique with concrete improvements, not an ADR, a work item, or a code change. Do not use it to make a binding decision (`osp-adr`), design a module interface (`osp-codebase-design`), or change code (`osp-build`).

### Input gate

A review needs at least one readable architecture diagram: an image (PNG/JPG/screenshot) or diagram source (Mermaid, PlantUML, C4 DSL). A prose description alone is not a diagram; stop and ask for one. Unreadable images follow the normalization notes in `references/diagram-types.md`. When the input passes, restate what was received in one sentence: the diagram count, types, and scope. Begin only after that restatement.

1. **Identify and inventory the diagrams**: record each diagram's type, notation, level, and scope. Supported families: C4, UML, deployment, sequence, data/integration, and infrastructure topology; `references/diagram-types.md` lists what each type should show. List the elements, relationships, boundaries, labels, and legend; for multiple diagrams, map corresponding elements by name. State what the diagram does not show; do not infer it from the repository or general knowledge.
2. **Review the 12 dimensions**: use `references/rubric.md`. For each dimension record a row with columns `Dimension | Status | Evidence | Judgment | Suggestion`. Status values are defined in `references/rubric.md`. Evidence cites the element or relationship name from the diagram. A judgment only follows from the evidence; never fill a gap with assumption. A suggestion names the concrete edit: add, rename, split, merge, or relabel. (Dimension 12 is a meta-check on the review itself, per the rubric.)
3. **Check cross-diagram consistency**: when more than one diagram is present, run the cross-diagram checks in `references/diagram-types.md`; a mismatch is a high-priority issue.
4. **Report**: deliver the critique in the client's language using the template below, dimensions in rubric order. Choose the top issues per the rubric's priority rule.

### Output template

```text
### Review verdict
Two sentences at most: what can be judged and the largest risk.

### Dimension review
| Dimension | Status | Evidence | Judgment | Suggestion |

### Top issues (3-5)
1. <issue> — evidence: <element>; why: <1-2 sentences>; fix: <concrete edit>.

### Suggested input
- <missing diagram or information that would change the verdict>

### Terms
- <term>: one-sentence explanation.
```

### Evidence and teaching

- For each top issue, add one or two sentences on why it matters (the teaching part); keep it short.
- Define each term at first use; style follows `../osp-workflow/teaching.md`.
- If the client asks for a revised diagram, say that this skill only gives advice; redrawing is a separate request.

### Done and evidence

Done when the input gate passed and the report follows the Procedure and template above; missing input is listed, not guessed.

## Gates

- Shared stage, evidence, review, and commit gates: `../osp-workflow/protocol.md`.
- Input gate and evidence discipline: Procedure (`### Input gate`, step 2); no repository reads.
- Rubric and status values: `references/rubric.md`.
- Client-facing language follows `../osp-workflow/teaching.md`.

## Stop

- Stop at the input gate; never review a diagram that is not there.
- Stop before ADR/decision work, triage, work items, board rows, or worklogs.
- No repository reads; the review is limited to the supplied diagrams.
- No file writes and no code changes; no redrawn diagram unless the client explicitly asks, and never silently.
- Never self-accept.
