---
name: osp-algorithm
description: '[Design & refactoring] Review algorithm pseudocode against a 10-dimension rubric, covering correctness, complexity, robustness, and evidence claims. Teaching review; stop when pseudocode or the problem statement is missing. Not an experiment or implementation.'
---

# OSP Algorithm

Review algorithm pseudocode against a 10-dimension rubric and return concrete improvements. Teaching review only.

## Trigger

- The client supplies algorithm pseudocode and a one-line problem statement and asks for a review.
- The algo-designer role is invoked to critique a proposed algorithm before it becomes an experiment or an implementation.
- Not an experiment run, not an implementation, and not a repository audit.

## Procedure

Review algorithm pseudocode as a teaching exercise; the output is a dimension-by-dimension critique with concrete improvements, not an experiment, an implementation, or an Algorithm Note. Do not use it to run an experiment (`osp-experiment`), write production code (`osp-build`), or make a metric/protocol decision.

### Input gate

A review needs the algorithm as text pseudocode (a code block is fine) and one line stating the problem it solves. If either is missing, stop and ask for it. An image of pseudocode is not accepted; ask for the text. Real source code is accepted when supplied, but the review stays at the pseudocode level: runtime details, libraries, and I/O are out of scope. When the input passes, restate what was received in one sentence: the algorithm's name or signature and the problem statement. Do not start reviewing before that restatement.

1. **Read the pseudocode**: identify the signature, input and output, data structures, control flow, and assumptions the pseudocode makes. Number the steps or lines so findings can cite them.
2. **Calibrate the context**: record the problem statement, constraints, and metric when supplied. If the metric or constraints are missing, continue but mark every affected judgment as `conditional`. Never invent the objective or the constraints.
3. **Review the 10 dimensions**: use `references/rubric.md`; for each dimension record a row with columns `Dimension | Status | Evidence | Judgment | Suggestion`. Take status values from `references/rubric.md`. Evidence cites a step or line, not a general impression. A judgment only follows from the evidence; mark assumptions explicitly. A suggestion names the concrete edit: add a guard, change a data structure, tighten the invariant, split the step, or add the missing measurement. The rubric's "experiment evaluation rigor" dimension checks the client's claims about evidence, not the pseudocode's style; do not score the pseudocode on it.
4. **Check correctness**: name the invariants, the termination argument, and the edge cases: empty input, single element, duplicates, negative or zero values, overflow, and the failure path. A missing termination or edge case is a high-priority issue.
5. **Check complexity**: derive time and space complexity from the pseudocode, naming the dominant operation and the input parameter that drives it. Give the worst case and, when clear, the average or best case. If the derivation depends on an assumption, state it.
6. **Report**: use the output template below, in the client's language. Keep the dimension order of the rubric. Select the three to five highest-impact issues; do not repeat every `not shown` row as a separate issue.

### Correctness and complexity

State the invariants, the termination argument, and the edge cases; give the time and space derivation with the dominant operation and the input parameter. Mark a section `conditional` when it rests on a missing metric or constraint.

### Output template

```text
### Review verdict
Two sentences at most: what can be judged and the biggest correctness risk.

### Dimension review
| Dimension | Status | Evidence | Judgment | Suggestion |

### Correctness and complexity
- Invariants: <...>
- Termination: <...>
- Edge cases: <...>
- Time: <derivation and result>
- Space: <derivation and result>

### Top issues (3-5)
1. <issue> — evidence: <step or line>; why: <1-2 sentences>; fix: <concrete change>.

### Suggested input
- <missing problem, constraint, metric, or data detail>

### Terms
- <term>: one-sentence explanation.
```

### Evidence and teaching

- Cite pseudocode steps or lines; a finding without evidence is an opinion.
- For each top issue, add one or two sentences on why it matters; keep it short.
- Explain a term the first time it appears. Follow the style rules in `../osp-workflow/teaching.md`.
- If the client asks for corrected pseudocode, give it in the chat as a short snippet; never write files or implement the algorithm.

### Done and evidence

The input gate passed and the received pseudocode and problem were restated. Every rubric dimension has a status, evidence, judgment, and suggestion. Correctness and complexity sections are filled or marked `conditional`. Three to five top issues carry evidence, a short "why", and a concrete fix. Missing input is listed, not guessed.

## Gates

- Shared stage, evidence, review, and commit gates: `../osp-workflow/protocol.md`.
- Input gate: pseudocode as text plus one line stating the problem; if either is missing, stop and ask; an image of pseudocode is not accepted.
- Evidence gate: every finding cites a pseudocode step or line; no execution and no repository reads.
- Rubric: `references/rubric.md` defines the 10 dimensions and their status values; a correctness or termination defect ranks first; record worst-case time and space.
- Style and term explanations follow `../osp-workflow/teaching.md`.

## Stop

- Stop at the input gate; never review pseudocode that is not there.
- No execution, benchmark, test run, or profiler.
- No implementation, refactor, or Algorithm Note.
- No repository reads; the review is limited to the supplied pseudocode and problem statement.
- No metric or protocol invention (point to `osp-experiment` as a suggestion only) and no file writes.
- Never self-accept.
