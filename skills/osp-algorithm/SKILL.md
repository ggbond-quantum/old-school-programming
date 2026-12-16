---
name: osp-algorithm
description: '[Design & refactoring] Review algorithm pseudocode against a 10-dimension rubric, covering correctness, complexity, robustness, and evidence claims. Teaching review; stop when pseudocode or the problem statement is missing. Not an experiment or implementation.'
---

# OSP Algorithm

Review algorithm pseudocode against a 10-dimension rubric and return concrete
improvements. Teaching review only.

## Trigger

- The client supplies algorithm pseudocode plus a one-line problem statement
  for review, or the algo-designer role critiques a proposed algorithm
  before it becomes an experiment or implementation.
- Not an experiment run (`osp-experiment`), implementation (`osp-build`),
  metric/protocol decision, or repository audit.

## Procedure

### Input gate

A review needs the algorithm as text pseudocode (a code block is fine) and
one line stating the problem it solves. Missing either: stop and ask. An
image of pseudocode is not accepted; ask for text. Real source code is
accepted, but the review stays at pseudocode level — runtime details,
libraries, I/O are out of scope. When input passes, restate the algorithm's
name or signature and the problem in one sentence, then begin.

1. Read the pseudocode: signature, input/output, data structures, control
   flow, assumptions. Number the steps or lines so findings can cite them.
2. Calibrate: record the problem statement, constraints, and metric when
   supplied; missing metric or constraints → mark affected judgments
   `conditional`. Never invent the objective or constraints.
3. Review the 10 dimensions with `references/rubric.md`: one row per
   dimension, `Dimension | Status | Evidence | Judgment | Suggestion`; status
   values come from the rubric. Evidence cites a step or line; judgment
   follows only from evidence; mark assumptions; a suggestion names the
   concrete edit. Dimension 10 is a meta-check on evidence claims.
4. Run the rubric's correctness and complexity checklists; a missing
   termination or edge case is a high-priority issue.
5. Report in the client's language, rubric order, highest-impact issues per
   the rubric's priority rule.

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

- One or two sentences per top issue on why it matters.
- Explain a term at first use; style follows `../osp-workflow/teaching.md`.
- Corrected pseudocode stays a chat snippet; never write files or implement.

Done when the input gate passed and the report follows the template; missing
metrics or constraints stay `conditional`, never guessed.

## Gates

- Shared stage, evidence, review, and commit gates: `../osp-workflow/protocol.md`.
- Input, evidence, and rubric gates: Procedure and `references/rubric.md`;
  no execution and no repository reads.
- Style and term explanations follow `../osp-workflow/teaching.md`.

## Stop

- Stop at the input gate; never review pseudocode that is not there.
- No execution, benchmark, test run, or profiler.
- No implementation, refactor, or Algorithm Note.
- No repository reads; the review covers only the supplied pseudocode and
  problem statement.
- No metric or protocol invention (suggest `osp-experiment` only); no file
  writes.
- Never self-accept.