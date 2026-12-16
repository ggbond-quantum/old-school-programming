---
name: osp-architecture
description: '[Design & refactoring] Review architecture diagrams (C4, UML, deployment, sequence, data, topology) against a 12-dimension rubric and return concrete improvements. Teaching review; stop when no diagram is provided. Not a decision workflow.'
---

# OSP Architecture

Review architecture diagrams against a 12-dimension rubric and return
concrete improvements. Teaching review only.

## Trigger

- The client supplies architecture diagrams for review, or the architect
  role critiques a proposed architecture before it becomes a decision.
- Not a decision workflow (`osp-adr`), module design (`osp-codebase-design`),
  code change (`osp-build`), or repository audit.

## Procedure

### Input gate

A review needs at least one readable architecture diagram: an image
(PNG/JPG/screenshot) or diagram source (Mermaid, PlantUML, C4 DSL). Prose
alone is not a diagram; stop and ask. Unreadable images: see the
normalization notes in `references/diagram-types.md`. When input passes,
restate in one sentence what was received — count, types, scope — then begin.

1. Inventory each diagram: type, notation, level, scope; families are C4,
   UML, deployment, sequence, data/integration, topology
   (`references/diagram-types.md`). List elements, relationships, boundaries,
   labels, legend; map corresponding elements by name across diagrams. State
   what is not shown; never infer it from the repository or general
   knowledge.
2. Review the 12 dimensions with `references/rubric.md`: one row per
   dimension, `Dimension | Status | Evidence | Judgment | Suggestion`.
   Status values are defined in `references/rubric.md`. Evidence cites an
   element or relationship name; judgment follows only from evidence; a
   suggestion names the concrete edit. Dimension 12 is a meta-check on the
   review itself.
3. Multiple diagrams: run the cross-diagram checks in
   `references/diagram-types.md`; a mismatch is a high-priority issue.
4. Report in the client's language, dimensions in rubric order, top issues
   per the rubric's priority rule.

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

- Keep each top issue's why to one or two sentences.
- Define each term at first use; style follows `../osp-workflow/teaching.md`.
- A revised diagram is a separate request; this skill only gives advice.

Done: the input gate passed and the report follows the template; missing
input is listed, not guessed.

## Gates

- Shared stage, evidence, review, and commit gates: `../osp-workflow/protocol.md`.
- Input gate and evidence discipline: Procedure; no repository reads.
- Rubric and status values: `references/rubric.md`.
- Client-facing language follows `../osp-workflow/teaching.md`.

## Stop

- Stop at the input gate; never review a diagram that is not there.
- Stop before ADR/decision work, triage, work items, board rows, or worklogs.
- No repository reads; the review is limited to the supplied diagrams.
- No file writes, code changes, or silent redraws.
- Never self-accept.