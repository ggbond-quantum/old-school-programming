---
name: osp-algorithm
description: 'Run an Algorithm work item: formalize the problem, take the client-defined metric, establish a baseline, compare candidates, pre-register the protocol, create child Experiments, prove the instrument with RED/GREEN, and record the verdict. Use when the client asks for an algorithm design or a metric-driven comparison. Not for production feature work, a reproducible bug fix, or a standalone hypothesis (use osp-experiment).'
---

# OSP Algorithm

An Algorithm item is a **decision** work item. Its primary document is an
Algorithm Note; its experiments are **child work items**, not stages inside the
parent. The client owns the metric, the protocol approval, and the verdict; the
agent owns formalization and evidence.

Because those three calls are human-exclusive, each decision gate opens its
ticket only after a **decision-support brief** is written into the Algorithm
Note; the brief is gate-enforced. Teaching and explanation rules live in
`../osp-workflow/teaching.md`.

## Preconditions

- The client's algorithm question and the parent `K<n>` exist on the board.
- `.osp/capabilities.md` is present; a required capability missing is
  `BLOCKED: missing <capability>`.
- The metric is not yet defined by the agent. If the client has not defined it,
  open an algorithm decision ticket and stop; never infer the objective.

## Stage table

| # | Stage | Owner | Inputs | Outputs | Gate | Decision-support |
|---|---|---|---|---|---|---|
| 1 | Formalize | algo-designer | client question | Problem section (input, output, objective, constraints) | no method yet, no implementation | — |
| 2 | Metric gate | **client** | Problem + candidate metrics | Metric section finalized | **brief gate**: candidate table in the Note before the ticket | brief (three-piece) |
| 3 | Baseline and candidates | algo-designer | approved metric | baseline measurement + ≥ 2 candidates with trade-offs | same metric for baseline and candidates | — |
| 4 | Algorithm Note | algo-designer | stages 1–3 | `docs/algorithms/<date>-<title>.md`, status `draft` | template sections complete | — |
| 5 | Protocol gate | **client** | Protocol draft | frozen Protocol section | **brief gate**: protocol points explained before the ticket | brief (three-piece) |
| 6 | Child experiments | algo-designer | frozen protocol | child `K<n>` rows + Specs | every experiment is a child row with `parent` | — |
| 7 | Instrument TDD | algo-designer | child Specs | RED → GREEN evidence | failing output + passing command recorded | — |
| 8 | Run, measure, verdict | **client** | recorded results | verdict in Note + child Specs | **brief gate**: verdict options explained before the ticket | brief (three-piece) |
| 9 | Propagation and write-back | algo-designer | verdict | downstream updates, Note `accepted`, parent `done` | all children `done` before the parent closes | — |

## The decision briefs

Each client gate follows the same three-piece brief, written into the Algorithm
Note **before** the ticket opens (≤ 150 words, style rules in
`../osp-workflow/teaching.md`; the ticket carries a reference to the section):

1. **Plain-language restatement** — what this gate is asking, in one or two
   sentences a beginner can parse.
2. **Candidate trade-off table** —
   - metric gate: each metric candidate, its direction, its failure mode
     ("what goes unnoticed when this metric looks fine");
   - protocol gate: the protocol points in plain words — what pre-registration
     means and why the protocol freezes;
   - verdict gate: what adopt / reject / iterate each set in motion next.
3. **Self-check questions** — 1–3 questions the client should ask themselves,
   for example "if this metric improves but the product feels worse, whose
   failure is that?".

The reviewer checks brief presence and quality at the evidence gate; a gate
that reaches the client without its brief is blocked, not answered from chat.

## Shared gates

- The first step is `/osp-triage`: record type `algorithm`, family `decision`,
  size, attention budget, links, and create `K<n>`.
- `../osp-workflow/protocol.md` carries the commit request, worklog, review,
  merge, and acceptance gates.
- `../osp-workflow/teaching.md` carries the style rules and re-pitch protocol
  for all client-facing text.
- Child Experiments follow `osp-experiment`; the parent closes only after every
  child is done.

## Stage rules

- **Formalize** writes the Problem section: input, output, objective,
  constraints. No method yet, no implementation.
- **Metric gate** is a mandatory decision ticket; the agent may propose options
  in the brief but may not choose. Record the metric, its direction, and the
  acceptance threshold in the **Metric** section. When two or more candidate
  metrics have genuine defenders, the AM **must propose** a stress-test
  roundtable before the ticket (scenario 3 in
  `../osp-workflow/roundtable.md`); the user decides whether to convene, it
  is never a gate, and evidence-backed conclusions feed the brief through the
  AM handoff — the room never writes the Note or the ticket.
- **Baseline and candidates**: measure the current method with the same metric
  and record the command and data version; list at least two candidates with
  trade-offs and failure modes. A single candidate is a decision, not an
  algorithm experiment.
- **Protocol gate**: open a mandatory algorithm ticket with the pre-registered
  protocol (hypothesis, data, split, metric, stopping rule, compute budget).
  Do not run before the client approves. After approval, freeze the
  **Protocol** section; a later change is a new experiment.
- **Child experiments**: for each hypothesis or candidate comparison, create a
  child work item:

  ```
  python scripts/osp_board.py add "<experiment>" \
    --spec docs/specs/<date>-<experiment>.md --type experiment \
    --parent K<algorithm>
  python scripts/osp_board.py move K<child> doing
  ```

  Write the child Spec from `templates/spec/experiment-spec.md` and record
  `blocked_by` the parent's protocol approval. Record
  `protocol_source: K<algorithm>` in the child Spec. If the child stays within
  the approved metric, direction, threshold, stopping rule, and budget, it adds
  no human protocol touch; a change opens a new protocol ticket. The parent
  cannot close until every child is `done`.
- **Instrument TDD**: before running, write the evaluation/data-pipeline test
  (RED), then make it pass (GREEN). Record the failing output and the passing
  command in the Algorithm Note and the child Spec. The hypothesis is not the
  TDD target; the instrument is.
- **Run, measure, verdict**: record the exact command, data version, and raw
  numbers. The client gives the verdict: adopt / reject / iterate. A rejected
  hypothesis is a successful experiment when the instrument is trustworthy.
  Record the verdict in the Algorithm Note and the child Experiment Spec.
  Never self-accept.
- **Propagation and write-back**: update downstream Specs, ADRs, or TRDs, or
  mark them unaffected. Update the Algorithm Note status to `accepted` only
  after the client accepts. Rebuild the docs index, append the worklog, and
  move the parent to `done` only when all children are done.

## Rules

- No metric invention, no protocol edits after the run, no self-acceptance.
- No decision ticket without its brief in the Algorithm Note.
- Roundtable triggers and evidence discipline live in `../osp-workflow/roundtable.md`;
  the room never writes the Note or opens a ticket.
- Experiments are child rows with `parent`; do not stuff them into the parent.
- The Algorithm Note is the primary document; the child Spec is the evidence.
- Keep the note within its word budget; the template's sections are the contract.

## Checklist

- [ ] The client defined the metric and the protocol was approved before any run.
- [ ] Every client gate had its three-piece brief in the Note before the ticket.
- [ ] The baseline and candidates use the same metric.
- [ ] Every experiment is a child row with `parent` and a frozen pre-registration.
- [ ] The instrument has RED → GREEN evidence.
- [ ] The verdict and propagation are recorded; the note is accepted by the client.
