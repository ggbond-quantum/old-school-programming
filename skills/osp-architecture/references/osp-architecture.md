# OSP Architecture Review

## Purpose

Review one or more architecture diagrams as a teaching exercise. The output is a
dimension-by-dimension critique with concrete improvements. It is not an ADR, a
work item, or a code change.

## When to use / when not

Use when the client supplies a diagram and asks for a review, or when the
architect role is asked to critique a proposed architecture.

Do not use it to make a binding decision (`osp-adr`), to design a module
interface (`osp-codebase-design`), or to change code (`osp-build`).

## Input gate

A review needs at least one readable architecture diagram:

- an image (PNG/JPG/screenshot), or
- diagram source (Mermaid, PlantUML, C4 DSL).

A prose description alone is not a diagram; stop and ask for one. If an image
cannot be read or its labels are illegible, stop and ask for a text-format
diagram or a clearer image.

When the input passes, restate what was received in one sentence: the diagram
count, types, and scope. Do not start reviewing before that restatement.

## Procedure

### 1. Identify the diagrams

Record each diagram's type, notation, level, and scope. The supported families
are C4, UML, deployment, sequence, data/integration, and infrastructure
topology. `references/diagram-types.md` lists what each type should show.

### 2. Inventory the diagram

List the elements, relationships, boundaries, labels, and legend. For multiple
diagrams, map corresponding elements by name. State what the diagram does not
show; do not infer it from the repository or from general knowledge.

### 3. Review the 12 dimensions

Use `references/rubric.md`. For each dimension record:

| Dimension | Status | Evidence | Judgment | Suggestion |
|---|---|---|---|---|

Status values are defined in `references/rubric.md`.

Rules:

- Evidence cites the element or relationship name from the diagram.
- A judgment only follows from the evidence; never fill a gap with assumption.
- A suggestion names the concrete edit: add, rename, split, merge, or relabel.
- The rubric's "evaluation method" dimension checks the review itself, not the
  diagram; do not score the diagram on it.

### 4. Check cross-diagram consistency

When more than one diagram is present, check names, boundaries, data flows, and
deployment mapping across them. A mismatch is a high-priority issue.

### 5. Report

Use the output template below, in the client's language. Keep the dimension
order of the rubric. Select the three to five highest-impact issues; do not
repeat every `not shown` row as a separate issue.

## Output template

```text
## Review verdict
One or two sentences: what can be judged, and the largest risk.

## Dimension review
| Dimension | Status | Evidence | Judgment | Suggestion |

## Top issues (3-5)
1. <issue> - evidence: <element>; why: <1-2 sentences>; fix: <concrete edit>.

## Suggested input
- <missing diagram or information that would change the verdict>

## Terms
- <term>: one-sentence explanation.
```

## Evidence and teaching

- Cite diagram elements by name; a finding without evidence is an opinion.
- For each top issue, add one or two sentences on why it matters. This is the
  teaching part; keep it short.
- Explain a term the first time it appears. Follow the style rules in
  `../osp-workflow/teaching.md`.
- If the client asks for a revised diagram, say that this skill only gives
  advice; redrawing is a separate request.

## Boundaries

- No ADR, decision, triage, work item, board row, or worklog.
- No repository reads; the review is limited to the supplied diagrams.
- No file writes and no code changes.
- No redrawn diagram unless the client explicitly asks, and never silently.
- No Handoff section; external routing belongs to the role preflight and
  `.osp/capabilities.md`.

## Done and evidence

- The input gate passed and the received diagrams were restated.
- Every rubric dimension has a status, evidence, judgment, and suggestion.
- Three to five top issues carry evidence, a short "why", and a concrete fix.
- Missing input is listed, not guessed.
