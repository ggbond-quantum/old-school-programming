# Refactor Architecture Lane — T-large

This route is loaded by `osp-refactor` after triage. It handles a
behavior-preserving structural change that crosses module boundaries, changes a
widely used seam, or has no reliable behavior signal. It reuses the T-large scan,
document review, propagation, and integrated-acceptance machinery, minus product
and UX work.

## Stage table

| # | Stage | Owner | Artifact | Gate | Human |
|---|---|---|---|---|---|
| 1 | intake | router | parent `K<n>`, type `refactor`, T-large | intake | No |
| 2 | framing + parent Spec | pm (worker lead) + architect | eight-section parent Refactor Spec; requirement commit | framing + requirement commit | goal confirmation |
| 3 | full scan | `osp-architecture-scan` mode `full` | `.osp/context/scans/K<n>-architecture-scan.md` + receipt | scan | No |
| 4 | behavior baseline | `osp-baseline` mode `refactor` record | `## Behavior baseline` | baseline | No |
| 5 | target design | `osp-codebase-design` + `osp-architecture-design` | ADR draft with plain-language summary + SAD view deltas; finalizes the TRD opened at framing when a major route change appears | target design | No |
| 6 | doc review | `osp-doc-review` | `## Document review` | design review | No |
| 7 | target decision | client | target/one-way ticket; ADR accepted | decision | one-way ticket; reversible may batch |
| 8 | ticket execution | `osp-implement-spec` refactor mode | expand -> migrate -> contract tickets on the parent branch | per ticket | No |
| 9 | per-ticket verify + review | engineer + reviewer | baseline green + refactor lens | per ticket | No |
| 10 | propagation | `osp-propagate` | change TRD/SAD views/decision log/docs index | propagation | No |
| 11 | post-propagation review | `osp-doc-review` | second review verdict | design review | No |
| 12 | integrated acceptance | `osp-integrated-acceptance` refactor mode + `osp-merge` | tickets done, baseline verify, structure goal, merge+accept ticket | integrated acceptance + merge | Yes, 2-3 total |
| 13 | writeback + close | worker lead / reviewer; router closes | done gate | done | No |

## Rules

- The parent Refactor Spec has the eight fixed sections; the behavior contract
  and batch plan are mandatory.
- The full scan runs before target design; every architectural assertion has
  `file:line` evidence and the receipt matches HEAD.
- `osp-baseline` mode `refactor` records the behavior contract, full suite,
  characterization tests, and golden paths before the first structural change.
- `osp-codebase-design` and `osp-architecture-design` define the target and the
  SAD deltas; a one-way target gets an ADR and a target ticket, and a change TRD
  appears only when a major technical route changes.
- `osp-doc-review` checks the Spec, ADR, and SAD before the target
  decision and after propagation.
- The T-large refactor does not use `osp-decompose`; it uses one Spec and
  expand-contract tickets executed by `osp-implement-spec` in refactor mode.
- The parent branch is single; every ticket keeps the baseline green; no
  per-ticket merge.
- Propagation updates the change TRD, SAD views, decision log, and docs index;
  integrated acceptance checks the tickets, baseline verify, and structure goal.
- No child Ks; `osp-decompose`'s "no pure refactor child" rule still applies to
  Feature/Bug parents.

## Route checklist

- [ ] Triage recorded type `refactor`, T-large, decision class, budget, links,
      and capabilities.
- [ ] The parent Spec has all eight sections and a named target.
- [ ] The full scan artifact exists, cites `file:line`, and its receipt matches
      HEAD.
- [ ] The behavior baseline is recorded and green.
- [ ] The target design, ADR summary, and SAD view deltas exist; the change TRD
      exists when a major technical route changed.
- [ ] `osp-doc-review` has no open Blocker/High before the target decision.
- [ ] The client decided the one-way target, or the reversible target is
      batched into acceptance.
- [ ] The ticket plan covers expand/migrate/contract; every ticket keeps the
      baseline green.
- [ ] Propagation updated the change TRD (when one exists)/SAD views/decision log/docs index.
- [ ] Post-propagation doc review has no open Blocker/High.
- [ ] Integrated acceptance recorded the baseline verify, structure goal, and
      one merge+accept ticket.
- [ ] No child Ks, no per-ticket merge, and no server/console/CLI.
- [ ] The plugin rebuild is deferred until the parallel workflow sessions land.

## Refs

- Entry: `../SKILL.md`
- Protocol: `../../osp-workflow/protocol.md`
- Size rubric: `../../osp-triage/triage.md`
- Scan: `../../osp-architecture-scan/SKILL.md`
- Baseline: `../../osp-baseline/SKILL.md`
- Decompose boundary: `../../osp-decompose/SKILL.md`
- Integrated acceptance: `../../osp-integrated-acceptance/SKILL.md`
- Refactor Spec template: `templates/spec/refactor-spec.md`
