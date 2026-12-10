# Algorithm Decision Route — metric-driven decision work

This route is loaded by `osp-algorithm` after triage. It defines the stages,
owners, artifacts, gates, and decision-support for an Algorithm work item.
Shared gates live in `../../osp-workflow/protocol.md`; the decision brief and
teaching rules live in `../../osp-workflow/teaching.md`.

## Stage table

| # | Stage | Owner | Inputs | Outputs | Gate | Decision-support |
|---|---|---|---|---|---|---|
| 1 | Intake | algo-designer (user-initiated decision lead) | client question | `K<n>`, scope, decision class, budget | triage recorded | — |
| 2 | Framing + metric gate | algo-designer + client | problem, constraints, metric candidates | Algorithm Note draft shell + Metric section + candidate table | **brief gate**: candidate table in the Note before the ticket | brief (three-piece) |
| 3 | Formalize | algo-designer | confirmed framing | Problem section (input, output, objective, constraints) | no method yet, no implementation | — |
| 4 | Baseline and candidates | algo-designer | approved metric | baseline measurement + ≥ 2 candidates with trade-offs | same metric for baseline and candidates | — |
| 5 | Algorithm Note completion | algo-designer | stages 3–4 | `docs/algorithms/<date>-<title>.md`, status `draft` | template sections complete | — |
| 6 | Protocol gate | client | Protocol draft | frozen Protocol section | **brief gate**: protocol points explained before the ticket | brief (three-piece) |
| 7 | Child experiments | algo-designer | frozen protocol | child `K<n>` rows + Specs | every experiment is a child row with `parent` | — |
| 8 | Instrument TDD | algo-designer | child Specs | RED → GREEN evidence | failing output + passing command recorded | — |
| 9 | Run, measure, verdict | client | recorded results | verdict in Note + child Specs | **brief gate**: verdict options explained before the ticket | brief (three-piece) |
| 10 | Propagation and write-back | algo-designer | verdict | downstream updates, Note `accepted`, parent close | all children `done` before the parent closes | — |
| 11 | Close | algo-designer (decision lead) | all artifacts | board `done`; worklog | done gate | — |

The metric gate is part of framing: one client touch confirms the problem,
constraints, and the metric. The protocol and the verdict are the other two
client gates. Algorithm has no code merge and no separate acceptance gate; the
verdict is the acceptance.

## Extension checks

The decision lead reads the `Extensions:` line in `.osp/plan.md` at intake and
runs `python scripts/osp_extension.py check` when it names ids. An invalid
enabled registry is `BLOCKED: invalid extensions`. At each matching stage, apply
the enabled `checks`, document requirements, and the attached skill;
`advisory` adds checklist items, `required` blocks. See
`../../osp-extension/SKILL.md`.

## Framing and metric gate

- The client defines the metric; the agent may propose candidates in the brief
  but may not choose.
- Record the metric, its direction, and the acceptance threshold in the
  **Metric** section.
- When two or more candidate metrics have genuine defenders, the decision lead
  **must propose** a stress-test roundtable before the ticket (scenario 3 in
  `../../osp-workflow/roundtable.md`); the user decides whether to convene; it
  is never a gate, and evidence-backed conclusions feed the brief through the
  decision lead — the room never writes the Note or the ticket.
- A request with no client-defined metric is not ready; open the framing ticket
  and stop. Never infer the objective.

## The decision briefs

Each client gate follows the same three-piece brief, written into the Algorithm
Note **before** the ticket opens (≤ 150 words; style rules in
`../../osp-workflow/teaching.md`; the ticket carries a reference to the
section):

1. **Plain-language restatement** — what this gate is asking, in one or two
   sentences a beginner can parse.
2. **Candidate trade-off table** — metric candidates with direction and failure
   mode; protocol points in plain words; or what adopt / reject / iterate each
   sets in motion.
3. **Self-check questions** — 1–3 questions the client should ask themselves.

The reviewer checks brief presence and quality at the evidence gate; a gate
that reaches the client without its brief is blocked, not answered from chat.

## Propagation and close

- Update downstream Specs, ADRs, or TRDs, or mark them unaffected.
- Set the Algorithm Note status to `accepted` only after the client accepts.
- Rebuild the docs index, append the worklog, and move the parent to `done`
  only when all children are done.
- No code merge and no separate acceptance gate; the verdict is the acceptance.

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
- [ ] The instrument has RED → GREEN evidence.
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
