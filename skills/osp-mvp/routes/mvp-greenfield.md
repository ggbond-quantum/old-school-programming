# MVP Greenfield Route — always T-large

This route is loaded by `osp-mvp` after triage. Stage facts live only in the
table; shared gates: `../../osp-workflow/protocol.md`; entry checklist:
`../../osp-triage/triage.md`; documents: `../../osp-workflow/doc-system.md`.

## Stage table

| # | Stage | Owner | Artifact | Gate | Human |
|---|---|---|---|---|---|
| 1 | intake | router | `K<n>`, type `mvp`, T-large, entry checks, four-gate budget | intake | No |
| 2 | problem definition | pm (worker lead) | `osp-problem-definition`; PRD overview + phase doc; parent Spec skeleton; TRD on major route change; requirement commit | requirement commit + G1 | Yes (G1) |
| 3 | MVP scope | pm (worker lead) | In/out list, success metric, demo path -> PRD phase list + parent Spec acceptance themes | delta + G2 | Yes (G2) |
| 4 | greenfield recon | architect | Repository, toolchain, dependencies, references, constraints; claims cite reachable sources; unknowns explicit | recon | No |
| 5 | design | pm (UX, conditional), architect, algo-designer (PM-dispatched) | `osp-prd` UX contract (user-visible only); `osp-codebase-design` blank-slate mode -> `docs/CONTEXT.md` + SAD delta; architecture cold-start via `osp-architecture-design` -> SAD `0.1.0`, change TRD, ADR(s) with plain-language summary, decision-log seed; algorithm design (conditional) -> Algorithm Note or waiver | delta | No |
| 6 | design review | reviewer | `osp-doc-review` on SAD/PRD/TRD/ADR/Algorithm Note where present; no open Blocker/High | design review | No |
| 7 | architecture decision | client (PM presents) | One-way-door ticket referencing the ADR summary and SAD `0.1.0` | decision (G3) | Yes |
| 8 | decomposition | worker lead + architect | `osp-tickets` slice validity; one foundation child + 2-5 vertical slices, total <=6; child Spec skeletons; parent child index; board `parent` | decomposition | No |
| 9 | child delivery | each child's roles (PM-dispatched) | `../../osp-feature/routes/feature-agile.md` + `osp-build` parent-branch mode; foundation first; verification stays green | per child | No |
| 10 | propagation + post-propagation review | architect or algo-designer (propagate); reviewer (doc review) | `osp-propagate`: SAD/decision log, PRD, TRD, ADR links, docs index, stale-reference sweep; `osp-doc-review` second verdict | propagation + design review | No |
| 11 | integrated acceptance | router + client (PM presents) | `osp-integrated-acceptance` mvp mode + `osp-pr` merge recipe (`../../osp-pr/references/merge.md`): evidence table, full suite, clean-environment quickstart, SAD/PRD check, client demo; one merge | acceptance + merge (G4) | Yes |
| 12 | writeback and close | pm / reviewer; router closes | Parent done gate | done | No |

Worker order: `PM -> architect or algo-designer -> engineer -> reviewer -> PM`;
the PM picks the designer by content; no algorithm content records the waiver.
Commit flow per `../../osp-workflow/delivery-git.md`: stage 2 is the requirement
commit; architecture documents join the post-review batch.

## Client gates and budget

- **G1** after problem definition: confirm problem, boundaries, MVP intent.
- **G2** after MVP scope: approve the in/out list, success metric, demo path.
- **G3** after design review: decide the one-way doors, approve SAD `0.1.0`.
- **G4** after integrated acceptance: accept the MVP and the single merge
  (evidence table + merge+accept ticket); router merges.
- Budget: framing 1, decision 2 (G2, G3), merge 0 (folded into G4),
  acceptance 1, total 4.

## Documents and versioning

- Living PRD `docs/prd/index.md` + phase document; living SAD `docs/sad/`;
  change TRD `docs/trd/<date>-<slug>/`; ADRs `docs/adr/<date>-<slug>.md`;
  Algorithm Note in `docs/algorithms/` when algorithm content exists; parent
  and child Specs `docs/specs/`; glossary `docs/CONTEXT.md`.
- Sole writers: PM for the living PRD, architect for SAD/change TRD; each role
  writes its own Spec. The parent Spec holds the scope checklist, acceptance
  themes, child index, and integration criteria.
- The foundation child creates the root `VERSION` file at `0.1.0`.

## Decomposition and foundation

- `osp-tickets` owns slice validity at stage 8; the caps stay here.
- Exactly one foundation child, created first; Two to five vertical-slice
  children after it; six children in total at most. Every child is a Feature,
  T-small or T-medium; a T-large child means failed decomposition — split again.
- Children carry `parent: K<n>`; one parent branch (`mvp/K<n>-<slug>`); one
  merge.
- Foundation acceptance: scaffold + dependency manifest; a test framework with
  a passing smoke test; lint/format; a reproducible verify command; CI or local
  equivalent; a root `VERSION` file at `0.1.0`; a README quickstart from a
  clean environment. No product features, deployment, or monitoring.

## Done definition

The parent row moves to `done` only when all hold:

1. The walking skeleton runs; every in-scope capability is demonstrable
   through a real entry point, not only a test path.
2. All tests pass in a clean environment via the README quickstart in one
   attempt; the SAD and PRD agree with the implementation; `osp_sad_check.py`
   and the docs index check pass.
3. No Blocker or High is open; all children are `done`, the parent's
   integration criteria are checked, and the parent branch is merged once.
4. The client personally runs the demo and accepts the MVP.

## Stop rules

MVP-specific stops; shared entry checks: `../../osp-triage/triage.md`.

| Condition | Response |
|---|---|
| Deployment or hosting inside the MVP | Keep out; Feature after acceptance. |
| No subagent for the recon | Report blocker and stop; no solo fallback. |
| SAD version unreadable | Resolve the version source before G3. |
| Client silent at G2, G3, or G4 | Block; never auto-approve. |
| SAD and code disagree | Block; architect corrects SAD first. |
| Quickstart fails from clean environment | Not done; fix foundation or child. |

## Route checklist

- [ ] Entry checks passed; stage 2 requirement commit; PRD overview + phase
      doc before G1; scope artifacts before G2.
- [ ] Recon cites reachable sources; SAD `0.1.0`, change TRD, ADR(s),
      decision-log seed, Algorithm Note or waiver before design review;
      `osp-doc-review` and G3 recorded.
- [ ] One foundation child plus two to five slices; parent-branch delivery;
      propagation + review done; acceptance evidence, full suite,
      clean-environment quickstart, SAD/PRD check, client demo; parent done
      gate passed; no new document type, server, database, console, or CLI.

## Refs

- Entry: `../SKILL.md`; protocol: `../../osp-workflow/protocol.md`; documents:
  `../../osp-workflow/doc-system.md`; rubric: `../../osp-triage/triage.md`
- Child lane: `../../osp-feature/routes/feature-agile.md`; decomposition:
  `../../osp-tickets/SKILL.md`; attention tickets: `/osp-attention`
- Lane skills: `osp-codebase-design`, `osp-architecture-design`, `osp-prd`,
  `osp-doc-review`, `osp-propagate`, `osp-integrated-acceptance`