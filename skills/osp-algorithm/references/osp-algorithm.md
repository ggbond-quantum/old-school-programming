# OSP Algorithm

An Algorithm item is a **decision** work item. Its primary document is an
Algorithm Note; its experiments are **child work items**, not stages inside the
parent. The client owns the metric, the protocol approval, and the verdict; the
agent owns formalization and evidence.

Each client gate opens its ticket only after a plain-language brief is written
into the Algorithm Note; the style rules live in `../osp-workflow/teaching.md`.

## Preconditions

- The client's algorithm question and the parent `K<n>` exist on the board.
- `.osp/capabilities.md` is present; a required capability missing is
  `BLOCKED: missing <capability>`.
- The metric is not yet defined by the agent. If the client has not defined it,
  open an algorithm decision ticket and stop; never infer the objective.

## Route

`routes/algorithm-decision.md` owns the stage table, owners, artifacts, gates,
and decision-support column. The route runs eleven stages: intake -> framing +
metric gate -> formalize -> baseline and candidates -> Algorithm Note completion
-> protocol gate -> child experiments -> instrument TDD -> run/measure/verdict ->
propagation and write-back -> close.

The metric gate is part of framing: one client touch confirms the problem,
constraints, and metric. The protocol and the verdict are the other two client
gates. Algorithm has no code merge and no separate acceptance gate; the verdict
is the acceptance.

## Gates

- Metric gate: the client defines the metric, its direction, and the acceptance
  threshold; the agent may propose candidates in the brief but may not choose.
- Protocol gate: the client approves the pre-registered protocol before any
  run. After approval the protocol is frozen; a later change is a new
  experiment.
- brief gate: every client gate has its brief in the Algorithm Note before the
  ticket opens; a gate without its brief is blocked, not answered from chat.
- Child experiments: every experiment is a child row created with
  `--parent K<algorithm>` and records `protocol_source: K<algorithm>`. Within the approved metric, direction,
  threshold, stopping rule, and budget it adds no human protocol touch; a change
  opens a new protocol ticket. The parent closes only after every child is
  `done`.
- Instrument gate: the evaluation/data-pipeline test runs RED -> GREEN before
  the real run; the instrument is the TDD target, not the hypothesis.
- Verdict gate: the client gives `adopt` / `reject` / `iterate`; the agent never
  self-accepts. A rejected hypothesis is a successful experiment when the
  instrument is trustworthy.
- Propagation gate: update downstream Specs/ADRs/TRDs or mark them unaffected;
  the Note becomes `accepted` only after the client accepts; rebuild the docs
  index and append the worklog.

## Rules

- No metric invention, no protocol edits after the run, no self-acceptance.
- No decision ticket without its brief in the Algorithm Note.
- Roundtable triggers and evidence discipline live in
  `../osp-workflow/roundtable.md`; the room never writes the Note or opens a
  ticket.
- Experiments are child rows with `parent`; do not stuff them into the parent.
- The Algorithm Note is the primary document; the child Spec is the evidence.

## References

- Route: `routes/algorithm-decision.md`
- Shared gates: `../osp-workflow/protocol.md`
- Teaching: `../osp-workflow/teaching.md`
- Roundtable: `../osp-workflow/roundtable.md`
- Algorithm Note template: `templates/spec/algorithm-note.md`
- Experiment: `../osp-experiment/SKILL.md`
- Size rubric: `../osp-triage/triage.md`
