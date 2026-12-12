# Architecture Decision Route — standalone structural decision

This route is loaded by `osp-architecture` after triage. It defines the stages,
owners, inputs, outputs, gates, and decision-support for a standalone
architecture decision. Shared gates live in `../../osp-workflow/protocol.md`;
the decision brief and teaching rules live in `../../osp-workflow/teaching.md`
and the decision-support ADR.

## Stage table

| # | Stage | Owner | Inputs | Outputs | Gate | Decision-support |
|---|---|---|---|---|---|---|
| 1 | Intake | architect (user-initiated decision lead) | client question | `K<n>`, scope, decision question, decision class | triage recorded; class = one-way / two-way | — |
| 2 | Framing | architect + client | the question, scope, constraints | confirmed problem, boundaries, acceptance, decision question | framing gate; client confirms | — |
| 3 | Full-repo scan | architect | repo at HEAD | `.osp/context/architecture-scan.md` | repository tree, module boundaries, imports/coupling, data pipelines, schemas, entry points, and tests; every assertion carries `file:line` evidence and no edge is invented | checkpoint explanation |
| 4 | Domain model | architect | scan, client vocabulary | `docs/CONTEXT.md` + glossary delta | delta uses the glossary | checkpoint explanation |
| 5 | Codebase design | architect | scan, glossary | TRD module/seam map + conventions delta | deep-module boundaries justified | checkpoint explanation |
| 6 | Architecture design | architect | stages 3–5 outputs | TRD spine + NFR sweep + component map + **ADR draft with brief** | design methods followed; brief written | checkpoint explanation |
| 7 | Review | reviewer | ADR/TRD drafts | consistency verdict | **brief presence and quality checked**; ADR/TRD consistent | — |
| 8 | Decision | client | reviewed ADR + brief | one-way-door ticket; ADR accepted | **brief gate**: no brief, no ticket | brief = gate |
| 9 | Propagation and write-back | architect | accepted ADR | SAD views + decision log + ADR links + docs index | docs index rebuilt; SAD-vs-decision consistent | — |
| 10 | Close | architect (decision lead) | all artifacts | board `done`; worklog | done gate; no open Blocker/High | — |

UX is inserted after framing and before domain modeling only when the decision
is user-visible. The design methods are `osp-domain-modeling`,
`osp-codebase-design`, and `osp-architecture-design`; this workflow owns the
decision item and its gates.

## Extension checks

The decision lead reads the `Extensions:` line in `.osp/plan.md` at intake and
runs `python scripts/osp_extension.py check` when it names ids. An invalid
enabled registry is `BLOCKED: invalid extensions`. At each matching stage, apply
the enabled `checks`, document requirements, and the attached skill;
`advisory` adds checklist items, `required` blocks. See
`../../osp-workflow/osp-extension.md`.

## Gates

- Framing: the client confirms the decision question, scope, constraints, and
  acceptance. A request that is really a product feature is re-triaged to
  `osp-feature`; code work is re-triaged to `osp-refactor` or `osp-bug`.
- Decision class: a two-way door may skip review with a signed evidence gate
  that records why; a one-way door runs the full pipeline and never skips
  review.
- Brief: the ADR carries a `## Plain-language summary` before the ticket opens;
  no brief, no ticket. A one-way-door decision without a brief returns to design
  and never reaches the client.
- Roundtable: when two or more viable designs remain, the decision lead proposes
  an option-comparison roundtable; before a one-way-door ticket opens, it
  proposes a stress test (`../../osp-workflow/roundtable.md`). The user decides;
  never a gate, never a ticket.
- Decision: the client owns the one-way door and the ADR acceptance; a rejected
  decision returns to design.
- Propagation: update the SAD views, decision log, ADR links, and docs index;
  the docs index must be rebuilt and the SAD must agree with the latest
  decision.
- Close: move the board row to `done` only after the ADR is accepted, write-back
  is complete, and no Blocker/High is open. The architecture decision is the
  acceptance; there is no code merge and no separate acceptance gate.

## Decision-lead checklist

- [ ] Triage recorded type `architecture`, family `decision`, size, decision
      class, budget, links, and capabilities.
- [ ] Framing recorded the decision question, scope, constraints, and
      acceptance; the client confirmed.
- [ ] Full-repo scan exists with `file:line` evidence and no load-bearing
      unknown.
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
