---
name: osp-algorithm
description: 'Run an Algorithm work item: formalize the problem, take the client-defined metric, establish a baseline, compare candidates, pre-register the protocol, create child Experiments, prove the instrument with RED/GREEN, and record the verdict. Use when the client asks for an algorithm design or a metric-driven comparison. Not for production feature work, a reproducible bug fix, or a standalone hypothesis (use osp-experiment).'
---

# OSP Algorithm

An Algorithm item is a **decision** work item. Its primary document is an
Algorithm Note; its experiments are **child work items**, not stages inside the
parent. The client owns the metric, the protocol approval, and the verdict; the
agent owns formalization and evidence.

## Preconditions

- The client's algorithm question and the parent `K<n>` exist on the board.
- `.osp/capabilities.md` is present; a required capability missing is
  `BLOCKED: missing <capability>`.
- The metric is not yet defined by the agent. If the client has not defined it,
  open an algorithm decision ticket and stop; never infer the objective.

## Shared gates

- The first step is `/osp-triage`: record type `algorithm`, family `decision`,
  size, attention budget, links, and create `K<n>`.
- `../osp-workflow/protocol.md` carries the commit request, worklog, review,
  merge, and acceptance gates.
- Child Experiments follow `osp-experiment`; the parent closes only after every
  child is done.

## 1. Formalize

Write the problem in the Algorithm Note: input, output, objective, constraints.
No method yet, no implementation.

## 2. Metric gate

The client defines the metric, its direction, and the acceptance threshold.
Record it in the **Metric** section. This is a mandatory decision ticket; the
agent may propose options but may not choose.

## 3. Baseline and candidates

- Measure the current method with the same metric; record the command and data
  version.
- List at least two candidates with trade-offs and failure modes.

## 4. Algorithm Note

Create `docs/algorithms/<yyyy-mm-dd>-<title>.md` from
`templates/algorithm-note.md`. Fill Problem, Metric, Baseline, Candidates, and
Protocol. Status stays `draft` until the client accepts.

## 5. Protocol gate

Open a mandatory algorithm ticket with the pre-registered protocol (hypothesis,
data, split, metric, stopping rule, compute budget). Do not run before the client
approves. After approval, freeze the **Protocol** section; a later change is a
new experiment.

## 6. Child experiments

For each hypothesis or candidate comparison, create a child work item:

```
python scripts/osp_board.py add "<experiment>" \
  --spec docs/specs/<date>-<experiment>.md --type experiment \
  --parent K<algorithm>
python scripts/osp_board.py move K<child> doing
```

Write the child Spec from `templates/experiment-spec.md` and record
`blocked_by` the parent's protocol approval. Record
`protocol_source: K<algorithm>` in the child Spec. If the child stays within the
approved metric, direction, threshold, stopping rule, and budget, it adds no
human protocol touch; a change opens a new protocol ticket. The parent cannot
close until every child is `done`.

## 7. Instrument TDD

Before running, write the evaluation/data-pipeline test (RED), then make it pass
(GREEN). Record the failing output and the passing command in the Algorithm Note
and the child Spec. The hypothesis is not the TDD target; the instrument is.

## 8. Run, measure, verdict

- Record the exact command, data version, and raw numbers.
- The client gives the verdict: adopt / reject / iterate. A rejected hypothesis
  is a successful experiment when the instrument is trustworthy.
- Record the verdict in the Algorithm Note and the child Experiment Spec. Never
  self-accept.

## 9. Propagation and write-back

Update downstream Specs, ADRs, or TRDs, or mark them unaffected. Update the
Algorithm Note status to `accepted` only after the client accepts. Rebuild the
docs index, append the worklog, and move the parent to `done` only when all
children are done.

## Rules

- No metric invention, no protocol edits after the run, no self-acceptance.
- Experiments are child rows with `parent`; do not stuff them into the parent.
- The Algorithm Note is the primary document; the child Spec is the evidence.
- Keep the note within its word budget; the template's sections are the contract.

## Checklist

- [ ] The client defined the metric and the protocol was approved before any run.
- [ ] The baseline and candidates use the same metric.
- [ ] Every experiment is a child row with `parent` and a frozen pre-registration.
- [ ] The instrument has RED → GREEN evidence.
- [ ] The verdict and propagation are recorded; the note is accepted by the client.
