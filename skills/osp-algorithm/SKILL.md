---
name: osp-algorithm
description: '[Design & refactoring] Review algorithm pseudocode against a 10-dimension rubric, covering correctness, complexity, robustness, and evidence claims. Teaching review; stop when pseudocode or the problem statement is missing. Not an experiment or implementation.'
---

# OSP Algorithm

Review algorithm pseudocode against a 10-dimension rubric and return concrete
improvements. Teaching review only.

## Trigger

- The client supplies algorithm pseudocode and a one-line problem statement and
  asks for a review.
- The algo-designer role is invoked to critique a proposed algorithm before it
  becomes an experiment or an implementation.
- Not an experiment run, not an implementation, and not a repository audit.

## Modes

| Mode | Reference |
|---|---|
| review | `references/osp-algorithm.md` |

## Gates

- Input gate: pseudocode as text plus a one-line problem statement. If either is
  missing, stop and ask; an image of pseudocode is not accepted.
- Evidence gate: every finding cites a pseudocode step or line. No execution and
  no repository reads.
- Style and term explanations follow `../osp-workflow/teaching.md`.

## Stop

- Stop at the input gate; never review pseudocode that is not there.
- Stop before running, implementing, or writing an Algorithm Note.

## References

- Review contract: `references/osp-algorithm.md`
- 10-dimension rubric: `references/rubric.md`
