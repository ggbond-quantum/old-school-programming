# Bug Architecture Lane — T-large

This route is loaded by `osp-bug` after triage. It handles a Bug whose fix
changes module boundaries, data flow, or public contracts. The architecture
design procedure belongs to the architecture skills; this route defines the
sequence, the artifacts, the gates, and the human decisions.

## Stage table

| # | Stage | Owner | Artifact | Gate | Human |
|---|---|---|---|---|---|
| 1 | intake | router | Parent Bug `K<n>`, size T-large, severity | intake | P0 notification |
| 2 | framing + parent Spec | pm (worker lead) + client | `osp-bug-framing`: parent Bug Spec from `templates/spec/bug-spec.md`; six framing items; `osp-problem-definition` only when the expectation is contested; requirement commit | framing + requirement commit | Yes, once |
| 3 | impact analysis | architect | `osp-architecture-scan` mode `impact`: `.osp/context/scans/K<n>-impact.md` + receipt | impact | No |
| 4 | mainline baseline | architect + engineer | `osp-baseline` mode `record`: `## Mainline baseline` in the parent Spec (build, critical entry smoke, core pipeline golden path) | baseline (+ P0 containment exception) | P0 containment only |
| 5 | full-repo scan | architect | `osp-architecture-scan` mode `full`: `.osp/context/scans/K<n>-architecture-scan.md` + receipt | scan | No |
| 6 | architecture design | architect | `osp-domain-modeling` / `osp-codebase-design` / `osp-architecture-design` (sole SAD writer); ADR(s) with plain-language summary + SAD view deltas; finalizes the TRD opened at framing when a major route change appears; `osp-prototype` only when a question cannot be settled on paper | delta | No |
| 7 | design review | reviewer | `osp-doc-review`: `## Document review` (SAD/ADR/change TRD consistency) | design review | No |
| 8 | decision | client | One-way-door ticket; ADR accepted; plain-language summary referenced | decision | Yes |
| 9 | decomposition | worker lead + architect | `osp-decompose`: child Bug Ks only (T-small/T-medium) with `parent`; child Spec skeletons; parent child index | decomposition | No |
| 10 | child delivery | each child's roles (PM-dispatched) | Each child runs `bug-agile.md` with `osp-tdd` / `osp-build` / `osp-implement-spec` parent-branch mode; the baseline stays green after every child | per child | Child acceptance, batchable |
| 11 | propagation | architect | `osp-propagate`: change TRD / SAD views + decision log / ADR links / docs index / module map updated | propagation | No |
| 12 | post-propagation review | reviewer | `osp-doc-review`: second `## Document review` verdict | design review | No |
| 13 | integrated acceptance | router + client | `osp-integrated-acceptance` + `osp-merge`; `osp-baseline` mode `verify`; baseline green, observed behavior gone, regression retained, SAD/change-TRD check | integrated acceptance + merge | Yes |
| 14 | writeback + close | worker lead / reviewer; router closes | Parent done gate | done | No |

The parent Bug Spec is the requirement commit at stage 2. The architecture
documents stay uncommitted in the item worktree and join the delivery
post-review batch after the final code review, before merge; the client
decision reads the ADR from the worktree.

## Impact analysis gate

The impact analysis runs **after framing, before the baseline and the full
scan**, and it is targeted, not a full-repo scan.

- **Skill**: `osp-architecture-scan` mode `impact`.
- **Scope**: the modules the failure touches, the data pipelines it crosses
  (entry -> transform -> store/output), the blast radius, persisted data or
  schemas, and any public contract that changes.
- **Output**: `.osp/context/scans/K<n>-impact.md`, with `file:line` evidence for
  every affected module and pipeline, and a `## Receipt`.
- **Gate**: the artifact exists, and it names the golden paths that become the
  mainline baseline. No impact analysis, no baseline.

## Mainline baseline gate

The baseline is the **minimal trunk contract**: the build, the critical
entry-point smoke checks, and the core data-pipeline golden path. It is not a new
artifact type; it is a section in the parent Bug Spec.

- **Skill**: `osp-baseline` mode `record` before design; mode `verify` after
  every child and at integrated acceptance.
- **Output**: `## Mainline baseline` in the parent Spec with the exact commands
  and expected results.
- **Gate**: the baseline passes after every child delivery and at integrated
  acceptance. A child that breaks it is not done.
- **P0 containment**: when `main` is already red, a containment revert or
  fix-forward may merge without RED for the revert itself. Re-landing the fix
  still requires RED -> GREEN, and review/acceptance are never skipped. The
  containment merge is the only exception to "one merge per parent" and counts
  against the T-large budget.

## Full-repo scan gate

The scan is mandatory and runs **after the impact analysis, before architecture
design**.

- **Skill**: `osp-architecture-scan` mode `full`.
- **Scope**: repository tree, module boundaries, imports/coupling, data
  pipelines (entry -> transform -> store/output), schemas/config, entry points,
  tests, existing SAD views, the decision log, ADRs, and change TRDs.
- **Executor**: an independent read-only subagent; when no subagent exists, the
  main agent runs read-only and records `no subagent capability`.
- **Output**: `.osp/context/scans/K<n>-architecture-scan.md`, with `file:line`
  evidence for every architectural assertion and a `## Receipt`.
- **Gate**: the artifact exists, the receipt matches HEAD, skipped items are
  recorded, and no load-bearing assertion is unknown. No scan, no architecture
  design. The worker lead checks the receipt; the architect owns the content.

## Architecture design and decision

- `osp-domain-modeling` runs when the decision changes the domain vocabulary;
  `osp-codebase-design` produces the module/seam delta;
  `osp-architecture-design` is the sole SAD writer and produces the ADR(s) with
  the mandatory plain-language summary, the SAD view deltas, and a change-level
  TRD only when a major technical route changes.
- `osp-prototype` runs only when a design question cannot be settled on paper;
  the validated decision goes to the change TRD/ADR, and the prototype stays on
  `prototype/<K>-<slug>`.
- `osp-doc-review` checks all durable documents, including SAD-vs-latest-decision
  consistency, before the client decision.
- One-way doors are decided by the client using the ADR plain-language summary;
  if rejected, return to design.
- A defect's expected behavior is already fixed by framing; UX is not redesigned
  inside the Bug. New user-visible behavior is a Feature child.

## Parent and child

- `osp-decompose` turns the accepted ADR/change TRD/SAD views and parent Spec
  into child Bug Ks with Spec skeletons, `covers`/`verify` traces, and a coverage
  matrix.
- The parent Bug Spec holds the root cause, acceptance criteria, mainline
  baseline, child index, and integration criteria.
- Child work items are **Bug only** (T-small or T-medium) and carry
  `parent: K<n>`. A child Bug that grows to T-large means the decomposition
  failed; return to decomposition.
- New user-visible behavior is a Feature child (`parent=K<bug>`, `blocked_by`
  the scope-change framing decision), not a child Bug.
- One parent branch (`fix/K<n>-<slug>`); children commit sequentially on it in
  parent-branch mode; the parent merges once at close. No per-child branch or
  per-child merge.

## Propagation and integrated acceptance

- `osp-propagate` updates the change-level TRD links (when a TRD exists), the SAD views and decision
  log, ADR links, docs index, and module map, then runs a stale-reference sweep.
- `osp-doc-review` runs again after propagation and before acceptance.
- `osp-integrated-acceptance` builds the parent evidence table, runs the full
  verification suite, calls `osp-baseline` mode `verify`, checks the
  SAD/change-TRD updates, and prepares the merge+accept ticket.
- The parent closes only after all children are done, the mainline baseline is
  green, the parent Spec's integration criteria are checked, the living documents
  are updated, the docs index is rebuilt, and the client accepts the integrated
  result.
- The worker lead reports the parent work item, child ids, commit hashes,
  worklog paths, touches used versus budget (3 without P0 containment, 4 with
  it), and remaining risks.

## Route checklist

- [ ] Triage recorded T-large, severity, the architecture lane, budget, links,
      and capabilities.
- [ ] Parent Bug Spec exists with the root cause, integration criteria, and an
      empty child index.
- [ ] `osp-bug-framing` records the six framing items and the expectation
      source; contested expectations went through `osp-problem-definition`.
- [ ] Impact analysis exists with `file:line` evidence and names the golden
      paths for the baseline.
- [ ] `## Mainline baseline` exists with commands, expected results, and a
      recorded pass/fail.
- [ ] The full-repo scan artifact exists, cites `file:line`, has a receipt
      matching HEAD, and is referenced by the change TRD/ADR.
- [ ] The architecture deltas were produced by the design skills; one
      change-TRD/SAD writer; the ADR carries the plain-language summary.
- [ ] `osp-doc-review` ran before the decision: SAD agrees with the latest
      decision, no ADR is missing the summary, no open Blocker/High.
- [ ] One-way-door decision recorded; rejected decisions return to design.
- [ ] `osp-decompose` coverage is complete; child Ks are Bug only,
      T-small/T-medium, carry `parent`, and have Spec skeletons (or
      `.osp/plan.md` for T-small); no pure refactor child.
- [ ] One parent branch; no per-child merge gates; the baseline stayed green
      after every child; parent-branch mode was used.
- [ ] P0 containment, if used, is recorded and counted in the budget.
- [ ] `osp-propagate` updated the change TRD (when one exists)/SAD views/decision log/ADR
      links/docs index/module map.
- [ ] Post-propagation `osp-doc-review` has no open Blocker/High.
- [ ] Integrated acceptance recorded with the baseline verify and the
      SAD/change-TRD check; parent done gate passed.
- [ ] No server, database, console, or terminal CLI is started.

## Refs

- Entry: `../SKILL.md`
- Protocol: `../../osp-workflow/protocol.md`
- Size rubric: `../../osp-triage/triage.md`
- Agile child lane: `bug-agile.md`
- Bug Spec template: `templates/spec/bug-spec.md`
- Lane skills: `osp-bug-framing`, `osp-architecture-scan`, `osp-baseline`,
  `osp-doc-review`, `osp-decompose`, `osp-propagate`,
  `osp-integrated-acceptance`
- Attention tickets: `/osp-attention`
