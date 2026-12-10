# Architecture Decision Route — standalone structural decision

This route is loaded by `osp-architecture` after triage. It defines the stages,
owners, inputs, outputs, gates, and decision-support for a standalone
architecture decision. Shared gates live in `../../osp-workflow/protocol.md`;
the decision brief and teaching rules live in
`../../osp-workflow/teaching.md` and the decision-support ADR.

## Stage table

| # | Stage | Owner | Inputs | Outputs | Gate | Decision-support |
|---|---|---|---|---|---|---|
| 1 | Intake | architect (user-initiated decision lead) | client question | `K<n>`, scope, decision question, decision class | triage recorded; class = one-way / two-way | — |
| 2 | Framing | architect + client | the question, scope, constraints | confirmed problem, boundaries, acceptance, decision question | framing gate; client confirms | — |
| 3 | Full-repo scan | architect | repo at HEAD | `.osp/context/architecture-scan.md` + receipt | every assertion carries `file:line` evidence | checkpoint explanation |
| 4 | Domain model | architect | scan, client vocabulary | `docs/CONTEXT.md` + glossary delta | delta uses the glossary, not private synonyms | checkpoint explanation |
| 5 | Codebase design | architect | scan, glossary | TRD module/seam map + conventions delta | deep-module boundaries justified | checkpoint explanation |
| 6 | Architecture design | architect | stages 3–5 outputs | TRD spine + NFR sweep + component map + **ADR draft with brief** | design procedures followed; brief written | checkpoint explanation |
| 7 | Review | reviewer | ADR/TRD drafts | consistency verdict | **brief presence and quality checked**; ADR/TRD consistent | — |
| 8 | Decision | client | reviewed ADR + brief | one-way-door ticket; ADR accepted | **brief gate**: no brief, no ticket | brief = gate |
| 9 | Propagation and write-back | architect | accepted ADR | SAD views + decision log + ADR links + docs index | docs index rebuilt; SAD-vs-decision consistent | — |
| 10 | Close | architect (decision lead) | all artifacts | board `done`; worklog | done gate; no open Blocker/High | — |

UX is inserted after framing and before domain modeling only when the decision
is user-visible. The design procedures are `osp-domain-modeling`,
`osp-codebase-design`, and `osp-architecture-design`; this workflow owns the
decision item and its gates.

## Extension checks

The decision lead reads the `Extensions:` line in `.osp/plan.md` at intake and
runs `python scripts/osp_extension.py check` when it names ids. An invalid
enabled registry is `BLOCKED: invalid extensions`. At each matching stage, apply
the enabled `checks`, document requirements, and the attached skill;
`advisory` adds checklist items, `required` blocks. See
`../../osp-extension/SKILL.md`.

## Framing gate

- The client confirms the decision question, scope, constraints, and acceptance.
- The framing ticket is one human touch; the decision ticket is the second.
- A request that is really a product feature is re-triaged to `osp-feature`; a
  request that is really code work is re-triaged to `osp-refactor` or `osp-bug`.

## Decision-class compression

One pipeline; the decision class recorded at intake controls compression:

- **Two-way door**, reversible small decision: the decision lead may skip the
  review stage by signing an evidence gate that records why review is
  unnecessary. The brief is still required.
- **One-way door**: the full pipeline runs; review and the brief are never
  skipped. A one-way-door decision that arrives without a brief returns to
  stage 6 — the reviewer blocks the ticket, it does not reach the client.
- **Option comparison (stage 6)**: when two or more viable designs remain at
  the option checkpoint, the decision lead **must propose** a roundtable to weigh them
  (`architect`, `engineer`, `dev`; scenario 2 in
  `../../osp-workflow/roundtable.md`). The user decides; it is never a gate and
  never a ticket.
- **One-way-door stress test**: before the stage-8 ticket opens, the decision
  lead **must propose** a stress-test roundtable to attack the emerging decision
  (`architect`, `engineer`, `reviewer`; scenario 3 in
  `../../osp-workflow/roundtable.md`, independent mode suggested). The user
  decides whether to convene; it is never a gate and never a ticket.
  Evidence-backed conclusions feed the ADR's brief through the decision lead —
  the room never writes the ADR.

## The decision brief

Before the stage-8 ticket opens, the ADR carries a `## Plain-language summary`
section (≤ 150 words, beginner reader) that states **why** the decision is
being made. The ticket carries a reference to that section; the brief text
never lives in the ticket event. The brief follows the style rules in
`../../osp-workflow/teaching.md`. The client decides from the ADR and the brief,
not from chat history.

## Checkpoint explanations

Stages 3–6 have no client in the loop. When the decision lead presents their artifacts at
a checkpoint, attach a plain-language what / why / next note per
`../../osp-workflow/teaching.md`. Suggestion-level; no brief, no gate.

## Propagation and close

- Update the affected SAD views, the decision log, ADR links, and the docs index
  at write-back.
- Run `python scripts/osp_docs_index.py rebuild` and `check`.
- Run `python scripts/osp_sad_check.py` only when the SAD version pair moves.
- The architecture decision is the acceptance; there is no code merge and no
  separate acceptance gate.
- Move the board row to `done` only after the ADR is accepted and write-back is
  complete, with no open Blocker/High.

## Decision-lead checklist

- [ ] Triage recorded type `architecture`, family `decision`, size, decision
      class, budget, links, and capabilities.
- [ ] Framing recorded the decision question, scope, constraints, and
      acceptance; the client confirmed.
- [ ] Full-repo scan exists with `file:line` evidence and a receipt matching
      HEAD.
- [ ] Domain/glossary, codebase design, and architecture design outputs exist;
      one ADR/TRD writer.
- [ ] The ADR carries the plain-language summary; the reviewer checked it.
- [ ] The client decided the one-way door; the ADR is accepted.
- [ ] SAD views, decision log, ADR links, and docs index updated; no open
      Blocker/High.
- [ ] No product code, no server/console/CLI, and no merge.

## Refs

- Entry: `../SKILL.md`
- Protocol: `../../osp-workflow/protocol.md`
- Teaching: `../../osp-workflow/teaching.md`
- Roundtable: `../../osp-workflow/roundtable.md`
- Size rubric: `../../osp-triage/triage.md`
