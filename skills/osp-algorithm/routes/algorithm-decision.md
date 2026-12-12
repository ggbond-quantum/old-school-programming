# Algorithm Decision Route — metric-driven decision work

This route is loaded by `osp-algorithm` after triage. It defines the stages,
owners, artifacts, gates, and decision-support for an Algorithm work item.
Shared gates live in `../../osp-workflow/protocol.md`; the decision brief and
teaching rules live in `../../osp-workflow/teaching.md`.

## Stage table

| # | Stage | Owner | Inputs | Outputs | Gate | Decision-support |
|---|---|---|---|---|---|---|
| 1 | Intake | algo-designer (decision lead) | client question | `K<n>`, scope, decision class, budget | triage recorded | — |
| 2 | Framing + metric gate | algo-designer + client | problem, constraints, metric candidates | Algorithm Note draft shell + Metric section + candidate table | **brief gate**: candidate table in the Note before the ticket | brief |
| 3 | Formalize | algo-designer | confirmed framing | Problem section (input, output, objective, constraints) | no method yet, no implementation | — |
| 4 | Baseline and candidates | algo-designer | approved metric | baseline measurement + at least two candidates with trade-offs | same metric for baseline and candidates | — |
| 5 | Algorithm Note completion | algo-designer | stages 3–4 | `docs/algorithms/<date>-<title>.md`, status `draft` | template sections complete | — |
| 6 | Protocol gate | client | Protocol draft | frozen Protocol section | **brief gate**: protocol points explained before the ticket | brief |
| 7 | Child experiments | algo-designer | frozen protocol | child `K<n>` rows + Specs | every experiment is a child row with `parent` | — |
| 8 | Instrument TDD | algo-designer | child Specs | RED -> GREEN evidence | failing output + passing command recorded | — |
| 9 | Run, measure, verdict | client | recorded results | verdict in Note + child Specs | **brief gate**: verdict options explained before the ticket | brief |
| 10 | Propagation and write-back | algo-designer | verdict | downstream updates, Note `accepted`, parent close | all children `done` before the parent closes | — |
| 11 | Close | algo-designer (decision lead) | all artifacts | board `done`; worklog | done gate | — |

## Extension checks

The decision lead reads the `Extensions:` line in `.osp/plan.md` at intake and
runs `python scripts/osp_extension.py check` when it names ids. An invalid
enabled registry is `BLOCKED: invalid extensions`. At each matching stage, apply
the enabled `checks`, document requirements, and the attached skill;
`advisory` adds checklist items, `required` blocks. See
`../../osp-workflow/osp-extension.md`.

## Gates

- Framing + metric: the client confirms the problem, constraints, and metric in
  one touch. The agent may propose metric candidates in the brief but may not
  choose. A request with no client-defined metric is not ready; open the framing
  ticket and stop.
- Brief: each client gate follows the same brief, written into the Algorithm
  Note before the ticket opens; the reviewer checks brief presence and quality
  at the evidence gate.
- Protocol: the client approves the pre-registered protocol before any run;
  after approval the Protocol section is frozen and a later change is a new
  experiment.
- Child experiments: every experiment is a child row with `parent` and
  `protocol_source: K<algorithm>`; a child within the approved envelope adds no
  human protocol touch, and a change opens a new protocol ticket.
- Instrument: the evaluation/data-pipeline test runs RED -> GREEN before the
  run; the failing output and passing command are recorded in the Note and child
  Spec.
- Verdict: the client gives `adopt` / `reject` / `iterate`; a rejected
  hypothesis is a successful experiment when the instrument is trustworthy; the
  agent never self-accepts.
- Propagation: update downstream Specs/ADRs/TRDs or mark them unaffected; set
  the Note to `accepted` only after the client accepts; rebuild the docs index,
  append the worklog, and move the parent to `done` only when all children are
  done.
- Roundtable: when two or more candidate metrics have genuine defenders, the
  decision lead proposes a stress-test roundtable (`../../osp-workflow/roundtable.md`);
  the user decides, and it is never a gate.

## Decision-lead checklist

- [ ] Triage recorded type `algorithm`, family `decision`, size, budget, links,
      and capabilities.
- [ ] Framing + metric gate recorded the problem, constraints, metric,
      direction, and threshold; the client confirmed.
- [ ] The baseline and at least two candidates use the same metric.
- [ ] The Algorithm Note draft exists; the protocol was approved and frozen
      before any run.
- [ ] Child experiments are rows with `parent` and
      `protocol_source: K<algorithm>`.
- [ ] The instrument has RED -> GREEN evidence.
- [ ] The verdict and propagation are recorded; the Note is accepted; all
      children are done.
- [ ] No code merge, no product code, no server/console/CLI.

## Refs

- Entry: `../SKILL.md`
- Protocol: `../../osp-workflow/protocol.md`
- Teaching: `../../osp-workflow/teaching.md`
- Roundtable: `../../osp-workflow/roundtable.md`
- Experiment route: `../../osp-experiment/routes/experiment-validation.md`
- Size rubric: `../../osp-triage/triage.md`
