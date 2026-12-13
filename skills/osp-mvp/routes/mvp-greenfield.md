# MVP Greenfield Route — always T-large

This route is loaded by `osp-mvp` after triage. It defines the stages, the
stage owner, the artifact, the gate, and the human touch. Shared gates live in
`../../osp-workflow/protocol.md`; the entry checklist lives in
`../../osp-triage/triage.md`.

## Stage table

| # | Stage | Owner | Artifact | Gate | Human |
|---|---|---|---|---|---|
| 1 | intake | router | `K<n>`, type `mvp`, T-large, entry checks, four-gate budget | intake | No |
| 2 | problem definition | pm (worker lead) | `osp-problem-definition`; living PRD overview + phase document; TRD when a major route change appears; parent Spec skeleton; requirement commit | requirement commit + G1 | Yes (G1) |
| 3 | MVP scope | pm (worker lead) | In/out list, success metric, demo path -> PRD phase feature list + phase table + parent Spec acceptance themes | delta + G2 | Yes (G2) |
| 4 | greenfield recon | architect | Repository, documents, toolchain, external dependencies, reference implementations, constraints, and unknowns; every claim cites a reachable source; no invented import graph | recon | No |
| 5 | UX contract (conditional) | pm | `osp-prd` only when the MVP has a user-visible interface -> phase behavior and flows in the PRD | delta | No |
| 6 | domain model | architect | `osp-domain-modeling` -> `docs/CONTEXT.md` + SAD delta proposal | delta | No |
| 7 | initial codebase design | architect | `osp-codebase-design` blank-slate mode -> module map and seams -> SAD 05/08 + TRD module chapter | delta | No |
| 8 | architecture bootstrap | architect | `osp-architecture-design` bootstrap mode -> SAD at `0.1.0`; full change TRD; ADR(s) with plain-language summary; decision-log seed | delta | No |
| 9 | algorithm design (conditional) | algo-designer (PM-dispatched) | When the MVP has algorithm content: formal problem, metric, baseline, candidate table + Algorithm Note draft; otherwise a recorded design waiver | delta | No |
| 10 | design review | reviewer | `osp-doc-review`: SAD/PRD/TRD/ADR and Algorithm Note consistency; no open Blocker/High | design review | No |
| 11 | architecture decision | client (PM presents) | One-way-door ticket referencing the ADR summary and the SAD `0.1.0` | decision (G3) | Yes |
| 12 | decomposition | worker lead + architect | One foundation child + 2-5 vertical-slice children, total <=6; child Spec skeletons; parent child index; board `parent` | decomposition | No |
| 13 | child delivery | each child's roles (PM-dispatched) | `feature-agile.md` + `osp-build`/`osp-implement-spec` parent-branch mode; foundation first; verification stays green | per child | No |
| 14 | propagation | architect or algo-designer | `osp-propagate`: SAD views/decision log, PRD, TRD, ADR links, docs index, module map; stale-reference sweep | propagation | No |
| 15 | post-propagation review | reviewer | `osp-doc-review` second verdict | design review | No |
| 16 | integrated acceptance | router + client (PM presents) | `osp-integrated-acceptance` mvp mode + `osp-merge`: evidence table, full suite, clean-environment quickstart, SAD/PRD consistency, `osp_sad_check`, docs index check, client demo; one merge | acceptance + merge (G4) | Yes |
| 17 | writeback and close | pm / reviewer; router closes | Parent done gate | done | No |

Worker order: `PM -> architect or algo-designer -> engineer -> reviewer -> PM`.
The PM chooses the designer by content: architecture uses `architect`, algorithm
uses `algo-designer`; an MVP with no algorithm content records the waiver.

The parent Spec/PRD at stage 2 is the requirement commit. The architecture
documents stay uncommitted in the item worktree and join the delivery
post-review batch after the final code review, before merge; the G3 decision
reads the ADR from the worktree. Child delivery follows the same flow.

## Client gates

| Gate | Moment | Client decision | Artifact |
|---|---|---|---|
| G1 | After problem definition | Confirm the problem, boundaries, and MVP intent | Parent Spec framing section + PRD overview |
| G2 | After MVP scope | Approve the in/out list, success metric, and demo path | PRD phase feature list + phase table + parent Spec acceptance themes |
| G3 | After design review | Decide the one-way doors and approve SAD `0.1.0` | ADR(s) with plain-language summary + SAD summary; PM presents |
| G4 | After integrated acceptance | Accept the MVP and approve the single merge | Evidence table + merge+accept ticket; PM presents, router merges |

Attention budget: framing 1, decision 2 (G2 and G3), merge 0 (folded into G4),
acceptance 1, total 4. Grill rounds are dialogue inside the G1 ticket, not
separate gates; this accounting is scoped to the MVP route.

## Documents and versioning

- Living PRD: `docs/prd/index.md` plus the current phase document.
- Living SAD: `docs/sad/`.
- change TRD: `docs/trd/<date>-<slug>/`.
- ADRs: `docs/adr/<date>-<slug>.md`.
- Algorithm Note: `docs/algorithms/<date>-<slug>.md` when the MVP has algorithm
  content; otherwise the design waiver is recorded.
- Parent and child Specs: `docs/specs/`.
- Glossary: `docs/CONTEXT.md`.
- The document contract (ownership, version, revision history) lives in
  `../../osp-workflow/doc-system.md`; templates live under `templates/`.
- The PM is the sole living-PRD writer in bootstrap; the architect is the sole
  SAD/change-TRD writer; each role writes its own Spec.
- The parent Spec is the primary document; it holds the MVP scope checklist,
  the acceptance themes, the child index, and the integration criteria.
- The foundation child creates a root `VERSION` file at `0.1.0`.

## Lane skills

`osp-codebase-design` blank-slate mode, `osp-architecture-design` bootstrap
mode, and `osp-integrated-acceptance` mvp mode. `algo-designer` is dispatched
only when the MVP has algorithm content. `osp-problem-definition`,
`osp-domain-modeling`, `osp-prd`, `osp-doc-review`, `osp-build` (full,
implement-spec, and TDD contract), `osp-propagate`, and `osp-merge` are reused
unchanged.

## Decomposition and foundation

- Exactly one foundation child, created first.
- Two to five vertical-slice children after it; six children in total at most.
- Every child is a Feature and T-small or T-medium; a child that grows to
  T-large means the decomposition failed and must be split again.
- Children carry `parent: K<n>`; the parent Spec holds the child index and the
  integration criteria; one parent branch (`mvp/K<n>-<slug>`); one merge.
- Foundation acceptance: repository scaffold and dependency manifest; a runnable
  test framework with at least one passing smoke test; lint and format
  commands; a reproducible local verify command later children reuse; CI
  configuration (a local equivalent is enough); a root `VERSION` file at
  `0.1.0`; a hello-world-level runnable entry point; and a README quickstart
  that works from a clean environment.
- The foundation does not deliver product features, deployment, or monitoring.

## Done definition

The parent row moves to `done` only when all of the following hold:

1. The walking skeleton runs.
2. Every in-scope capability is demonstrable through a real entry point (CLI,
   HTTP, UI, or a library's public API), not only a test path.
3. All tests pass.
4. A clean environment follows the README quickstart in one attempt.
5. The SAD and PRD agree with the implementation; `osp_sad_check.py` and the
   docs index check pass.
6. No Blocker or High is open.
7. The client personally runs the demo path and accepts the MVP.
8. All children are `done`, the parent Spec's integration criteria are checked,
   and the parent branch is merged once.

## Failure and stop rules

| Condition | Response |
|---|---|
| Product code already exists | Refuse `mvp`; triage as Feature. |
| An accepted product SAD exists | Refuse `mvp`; triage as Feature or Bug. |
| `.osp/` is missing | Run `/osp-init` first. |
| The client wants deployment or hosting inside the MVP | Keep it out; create a Feature after acceptance. |
| A child grows to T-large | Decomposition failed; split it again. |
| No subagent is available for the greenfield recon | The main agent runs read-only and records the degradation. |
| The SAD version cannot be read from the project | Block and resolve the project version source before G3. |
| The client is silent at G2, G3, or G4 | Block; never auto-approve. |
| The SAD and the code disagree at acceptance | Block; the architect corrects the SAD first. |
| The README quickstart fails from a clean environment | MVP is not done; fix the foundation or the affected child. |

## Route checklist

- [ ] Triage recorded type `mvp`, T-large, the four-gate budget, links, and
      capabilities; all three entry checks passed.
- [ ] `K<n>` is `doing`; `.osp/plan.md` mirrors the parent Spec criteria.
- [ ] The PRD overview and the phase 1 document exist before G1.
- [ ] The MVP in/out list, success metric, and demo path are recorded before G2.
- [ ] The greenfield recon records reachable sources, explicit unknowns, and no
      invented import graph.
- [ ] The SAD, change TRD, ADR(s) with the plain-language summary, and the
      decision log seed exist before the design review.
- [ ] Algorithm content dispatched `algo-designer` and produced an Algorithm
      Note; otherwise the design waiver is recorded in `.osp/plan.md`.
- [ ] `osp-doc-review` ran before G3; no open Blocker/High.
- [ ] G3 recorded the one-way doors and the SAD `0.1.0` approval; the PM
      presented the ticket.
- [ ] Decomposition produced one foundation child plus two to five slices, six
      total at most; every child carries `parent`.
- [ ] Child delivery used parent-branch mode; the foundation ran first; no
      per-child branch or merge.
- [ ] `osp-propagate` updated the SAD views/decision log, PRD, TRD, ADR links,
      docs index, and module map.
- [ ] The post-propagation `osp-doc-review` has no open Blocker/High.
- [ ] Integrated acceptance recorded the evidence table, the full suite, the
      clean-environment quickstart, the SAD/PRD check, and the client demo;
      one merge+accept ticket.
- [ ] Writeback, docs index, worklog, and the parent done gate passed.
- [ ] No new document type, server, database, console, or terminal CLI is
      introduced.

## Refs

- Entry: `../SKILL.md`
- Protocol: `../../osp-workflow/protocol.md`
- Document system: `../../osp-workflow/doc-system.md`
- Teaching rules: `../../osp-workflow/teaching.md`
- Size rubric: `../../osp-triage/triage.md`
- Agile child lane: `../../osp-feature/routes/feature-agile.md`
- Lane skills: `osp-codebase-design`, `osp-architecture-design`,
  `osp-domain-modeling`, `osp-prd`, `osp-doc-review`, `osp-propagate`,
  `osp-integrated-acceptance`
- Attention tickets: `/osp-attention`
