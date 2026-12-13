# OSP Algorithm Review

## Purpose

Review algorithm pseudocode as a teaching exercise. The output is a
dimension-by-dimension critique with concrete improvements. It is not an
experiment, an implementation, or an Algorithm Note.

## When to use / when not

Use when the client supplies pseudocode and a one-line problem statement and
asks for a review, or when the algo-designer role is asked to critique an
algorithm before it is implemented or measured.

Do not use it to run an experiment (`osp-experiment`), to write production code
(`osp-build`), or to make a metric/protocol decision.

## Input gate

A review needs two things:

- the algorithm as text pseudocode (a code block is fine), and
- one line stating the problem it solves.

If either is missing, stop and ask for it. An image of pseudocode is not
accepted; ask for the text. Real source code is accepted as pseudocode when the
client supplies it, but the review stays at the pseudocode level and says so:
runtime details, libraries, and I/O are out of scope.

When the input passes, restate what was received in one sentence: the
algorithm's name or signature and the problem statement. Do not start reviewing
before that restatement.

## Procedure

### 1. Read the pseudocode

Identify the signature, input and output, data structures, control flow, and
the assumptions the pseudocode makes. Number the steps or lines so findings can
cite them.

### 2. Calibrate the context

Record the problem statement, constraints, and metric when supplied. If the
metric or constraints are missing, continue but mark every affected judgment as
`conditional`. Never invent the objective or the constraints.

### 3. Review the 10 dimensions

Use `references/rubric.md`. For each dimension record:

| Dimension | Status | Evidence | Judgment | Suggestion |
|---|---|---|---|---|

Status values are defined in `references/rubric.md`.

Rules:

- Evidence cites a step or line, not a general impression.
- A judgment only follows from the evidence; mark assumptions explicitly.
- A suggestion names the concrete edit: add a guard, change a data structure,
  tighten the invariant, split the step, or add the missing measurement.
- The rubric's "experiment evaluation rigor" dimension checks the client's
  claims about evidence, not the pseudocode's style; do not score the
  pseudocode on it.

### 4. Check correctness

Name the invariants, the termination argument, and the edge cases: empty input,
single element, duplicates, negative or zero values, overflow, and the failure
path. A missing termination or edge case is a high-priority issue.

### 5. Check complexity

Derive time and space complexity from the pseudocode, naming the dominant
operation and the input parameter that drives it. Give the worst case and, when
the pseudocode makes it clear, the average or best case. If the derivation
depends on an assumption, state it.

### 6. Report

Use the output template below, in the client's language. Keep the dimension
order of the rubric. Select the three to five highest-impact issues; do not
repeat every `not shown` row as a separate issue.

## Output template

```text
## Review verdict
One or two sentences: what can be judged, and the largest risk.

## Dimension review
| Dimension | Status | Evidence | Judgment | Suggestion |

## Correctness and complexity
- Invariants: <...>
- Termination: <...>
- Edge cases: <...>
- Time: <derivation and result>
- Space: <derivation and result>

## Top issues (3-5)
1. <issue> - evidence: <step or line>; why: <1-2 sentences>; fix: <concrete edit>.

## Suggested input
- <missing problem, constraint, metric, or data information>

## Terms
- <term>: one-sentence explanation.
```

## Evidence and teaching

- Cite pseudocode steps or lines; a finding without evidence is an opinion.
- For each top issue, add one or two sentences on why it matters. Keep it short.
- Explain a term the first time it appears. Follow the style rules in
  `../osp-workflow/teaching.md`.
- If the client asks for corrected pseudocode, give it in the chat as a short
  snippet; never write files or implement the algorithm.

## Boundaries

- No execution, benchmark, test run, or profiler.
- No implementation, refactor, or Algorithm Note.
- No repository reads; the review is limited to the supplied pseudocode and
  problem statement.
- No metric or protocol invention; if measurement is needed, point to
  `osp-experiment` as a suggestion only.
- No file writes.
- No Handoff section; external routing belongs to the role preflight and
  `.osp/capabilities.md`.

## Done and evidence

- The input gate passed and the received pseudocode and problem were restated.
- Every rubric dimension has a status, evidence, judgment, and suggestion.
- Correctness and complexity sections are filled or marked `conditional`.
- Three to five top issues carry evidence, a short "why", and a concrete fix.
- Missing input is listed, not guessed.
