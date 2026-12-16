# MVP Greenfield Route — always T-large

This route is loaded by `osp-mvp` after triage. Stage facts live only in the
table below; shared gates live in `../../osp-workflow/protocol.md`; the entry
checklist lives in `../../osp-triage/triage.md`; the document contract lives in
`../../osp-workflow/doc-system.md`.

## Stage table

| # | Stage | Owner | Artifact | Gate | Human |
|---|---|---|---|---|---|
| 1 | intake | router | `K<n>`, type `mvp`, T-large, entry checks, four-gate budget | intake | No |
| 2 | problem definition | pm (worker lead) | `osp-problem-definition`; living PRD overview + phase document; TRD when a major route change appears; parent Spec skeleton; requirement commit | requirement commit + G1 | Yes (G1) |
| 3 | MVP scope | pm (worker lead) | In/out list, success metric, demo path -> PRD phase feature list + phase table + parent Spec acceptance themes | delta + G2 | Yes (G2) |
| 4 | greenfield recon | architect | Repository, documents, toolchain, external dependencies, reference implementations, constraints, and unknowns; every claim cites a reachable source; no invented import graph | recon | No |
| 5 | design | pm (UX contract, conditional), architect, algo-designer (PM-dispatched) | `osp-prd` UX contract only when the MVP has a user-visible interface; `osp-codebase-design` domain-modeling recipe (`../../osp-codebase-design/references/domain-modeling.md`) -> `docs/CONTEXT.md` + SAD delta; `osp-codebase-design` blank-slate mode -> module map and seams; architecture bootstrap via `osp-architecture-design` bootstrap mode -> SAD at `0.1.0`, full change TRD, ADR(s) with plain-language summary, decision-log seed; algorithm design (conditional) -> formal problem, metric, baseline, candidate table + Algorithm Note draft, or a recorded design waiver | delta | No |
| 6 | design review | reviewer | `osp-doc-review`: SAD/PRD/TRD/ADR and Algorithm Note consistency where those documents exist; no open Blocker/High | design review | No |
| 7 | architecture decision | client (PM presents) | One-way-door ticket referencing the ADR summary and the SAD `0.1.0` | decision (G3) | Yes |
| 8 | decomposition | worker lead + architect | `osp-tickets` slice validity; one foundation child + 2-5 vertical-slice children, total <=6; child Spec skeletons; parent child index; board `parent` | decomposition | No |
| 9 | child delivery | each child's roles (PM-dispatched) | `../../osp-feature/routes/feature-agile.md` + `osp-build` parent-branch mode (`../../osp-build/references/implement-spec.md`); foundation first; verification stays green | per child | No |
| 10 | propagation + post-propagation review | architect or algo-designer (propagate); reviewer (doc review) | `osp-propagate`: SAD views/decision log, PRD, TRD, ADR links, docs index, module map, stale-reference sweep; `osp-doc-review` second verdict | propagation + design review | No |
| 11 | integrated acceptance | router + client (PM presents) | `osp-integrated-acceptance` mvp mode + the `osp-pr` merge recipe (`../../osp-pr/references/merge.md`): evidence table, full suite, clean-environment quickstart, SAD/PRD consistency, `osp_sad_check`, docs index check, client demo; one merge | acceptance + merge (G4) | Yes |
| 12 | writeback and close | pm / reviewer; router closes | Parent done gate | done | No |

Worker order: `PM -> architect or algo-designer -> engineer -> reviewer -> PM`.
The PM chooses the designer by content: architecture uses `architect`, algorithm
uses `algo-designer`; an MVP with no algorithm content records the waiver.

The parent Spec/PRD at stage 2 is the requirement commit. The architecture
documents stay uncommitted in the item worktree and join the delivery
post-review batch after the final code review, before merge; the G3 decision
reads the ADR from the worktree. Child delivery follows the same flow.

## Client gates and budget

- **G1** after problem definition: confirm the problem, boundaries, and MVP
  intent; artifact: parent Spec framing section + PRD overview.
- **G2** after MVP scope: approve the in/out list, success metric, and demo
  path; artifact: PRD phase feature list + phase table + parent Spec acceptance
  themes.
- **G3** after design review: decide the one-way doors and approve SAD `0.1.0`;
  artifact: ADR(s) with plain-language summary + SAD summary; PM presents.
- **G4** after integrated acceptance: accept the MVP and approve the single
  merge; artifact: evidence table + merge+accept ticket; PM presents, router
  merges.
- Attention budget: framing 1, decision 2 (G2 and G3), merge 0 (folded into G4),
  acceptance 1, total 4. Grill rounds are dialogue inside the G1 ticket, not
  separate gates.

## Documents and versioning

- Living PRD `docs/prd/index.md` + current phase document; living SAD
  `docs/sad/`; change TRD `docs/trd/<date>-<slug>/`; ADRs
  `docs/adr/<date>-<slug>.md`; Algorithm Note `docs/algorithms/<date>-<slug>.md`
  when algorithm content exists; parent and child Specs `docs/specs/`; glossary
  `docs/CONTEXT.md`.
- The PM is the sole living-PRD writer in bootstrap; the architect is the sole
  SAD/change-TRD writer; each role writes its own Spec. The parent Spec is the
  primary document: MVP scope checklist, acceptance themes, child index,
  integration criteria.
- The foundation child creates a root `VERSION` file at `0.1.0`.

## Decomposition and foundation

- `osp-tickets` (`../../osp-tickets/SKILL.md`) owns slice validity at stage 8;
  the caps below stay with this route.
- Exactly one foundation child, created first; Two to five vertical-slice
  children after it; six children in total at most. Every child is a Feature and
  T-small or T-medium; a child that grows to T-large means the decomposition
  failed and must be split again.
- Children carry `parent: K<n>`; the parent Spec holds the child index and
  integration criteria; one parent branch (`mvp/K<n>-<slug>`); one merge.
- Foundation acceptance: repository scaffold and dependency manifest; a runnable
  test framework with at least one passing smoke test; lint/format commands; a
  reproducible local verify command; CI configuration (a local equivalent is
  enough); a root `VERSION` file at `0.1.0`; a runnable hello-world entry point;
  and a README quickstart that works from a clean environment. The foundation
  delivers no product features, deployment, or monitoring.

## Done definition

The parent row moves to `done` only when all hold:

1. The walking skeleton runs; every in-scope capability is demonstrable through
   a real entry point (CLI, HTTP, UI, or a library's public API), not only a
   test path.
2. All tests pass in a clean environment following the README quickstart in one
   attempt; the SAD and PRD agree with the implementation; `osp_sad_check.py`
   and the docs index check pass.
3. No Blocker or High is open; all children are `done`, the parent Spec's
   integration criteria are checked, and the parent branch is merged once.
4. The client personally runs the demo and accepts the MVP.

## Stop rules

Routes and skills stop or block on the proven conditions; these MVP-specific
ones stay here while the shared entry checks live in
`../../osp-triage/triage.md`:

| Condition | Response |
|---|---|
| The client wants deployment or hosting inside the MVP | Keep it out; create a Feature after acceptance. |
| A child grows to T-large | Decomposition failed; split it again. |
| No subagent for the greenfield recon | Report the blocker and stop; there is no solo fallback. |
| The SAD version cannot be read | Block and resolve the project version source before G3. |
| The client is silent at G2, G3, or G4 | Block; never auto-approve. |
| The SAD and the code disagree at acceptance | Block; the architect corrects the SAD first. |
| The README quickstart fails from a clean environment | MVP is not done; fix the foundation or affected child. |

## Route checklist

- [ ] Entry checks passed and the stage 2 requirement commit exists; PRD
      overview and phase document exist before G1; in/out list, success metric,
      and demo path are recorded before G2.
- [ ] The greenfield recon cites reachable sources and explicit unknowns (no
      invented import graph); before the design review the SAD `0.1.0`, change
      TRD, ADR(s) with plain-language summary, decision-log seed, and the
      Algorithm Note or waiver exist; `osp-doc-review` and G3 are recorded.
- [ ] Decomposition produced one foundation child plus two to five slices (six
      total at most); child delivery used parent-branch mode; propagation and
      the post-propagation review completed; integrated acceptance recorded the
      evidence table, full suite, clean-environment quickstart, SAD/PRD check,
      and client demo; the parent done gate passed; no new document type,
      server, database, console, or CLI was introduced.

## Refs

- Entry: `../SKILL.md`
- Protocol: `../../osp-workflow/protocol.md`
- Document system: `../../osp-workflow/doc-system.md`
- Size rubric: `../../osp-triage/triage.md`
- Agile child lane: `../../osp-feature/routes/feature-agile.md`
- Decomposition: `../../osp-tickets/SKILL.md`
- Lane skills: `osp-codebase-design` (incl. domain-modeling),
  `osp-architecture-design`, `osp-prd`, `osp-doc-review`, `osp-propagate`,
  `osp-integrated-acceptance`
- Attention tickets: `/osp-attention`
