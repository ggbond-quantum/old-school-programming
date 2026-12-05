---
id: adr-2026-12-03-t-large-architecture-lane-skills
type: adr
work_item: K59
status: accepted
supersedes: null
owner: architect
created: 2026-12-03
---

# ADR: T-large architecture lane — phase skill contracts

- Date: 2026-12-03
- Status: accepted; document-system references amended 2026-12-05 per ADR 2026-12-04

## Context

The Feature and Bug T-large lanes already have stage tables in
`skills/osp-feature/routes/feature-architecture.md` and
`skills/osp-bug/routes/bug-architecture.md`. Most stages map to existing skills:
`osp-problem-definition`, `osp-ux`, `osp-domain-modeling`,
`osp-codebase-design`, `osp-architecture-design`, `osp-prototype`, `osp-tdd`,
`osp-build`, and `osp-implement-spec`. Seven stages are still route prose:

- full-repository architecture scan;
- targeted Bug impact analysis;
- Bug mainline baseline;
- ADR/change-TRD/SAD/UX/domain/codebase design review;
- parent-to-child decomposition;
- propagation;
- integrated acceptance.

Bug framing is also prose plus `templates/bug-spec.md`.

Since this ADR was accepted, the top-level document system changed. The SAD at
`docs/sad/` is now the current architecture truth, the project-level TRD 01–07
is archived, and a TRD is a per-change technical requirement at
`docs/trd/<date>-<change>.md`
([ADR 2026-12-04](2026-12-04-sad-as-top-level-architecture.md)). The
document-related decisions below are amended to that hierarchy; the skill
decisions are unchanged.

These stages carry the evidence that makes a T-large change safe: a scan that
proves the architecture claims, a baseline that keeps the trunk green, a
document review that catches contradictions, a decomposition that produces
executable child work, a propagation that leaves living documents consistent,
and an integrated acceptance that proves the parent.

Constraints: one parent branch with sequential child commits and one merge; no
server, database, console, terminal CLI, worktree, or PR dependency; markdown
state under `.osp/`; beginner-friendly explanations; human touches unchanged
(Feature T-large 3-14, Bug T-large 3-4).

## Decision

1. **Seven new skills.** Add `osp-architecture-scan`, `osp-baseline`,
   `osp-doc-review`, `osp-bug-framing`, `osp-decompose`, `osp-propagate`, and
   `osp-integrated-acceptance`. Each owns one stage or one shared evidence
   function; route files sequence them and the shared protocol holds the gates.
2. **Scan is one skill with two modes.** `osp-architecture-scan` runs `full` for
   Feature T-large and Bug T-large, and `impact` for Bug T-large. Feature and
   Bug both write per-item artifacts under `.osp/context/scans/K<n>-*.md`; the
   old single Feature path is retired. A scan is executed by an independent
   read-only subagent whenever one is available, and degrades to a read-only
   main-agent run with the degradation recorded. The skill and the route files do
   not mention or depend on an external repository analyser. Every architectural
   assertion carries `file:line` evidence and every scan ends with a receipt.
3. **Bug framing is a skill.** `osp-bug-framing` owns the six framing items, the
   expectation source, the severity confirmation, and the parent Bug Spec's
   Observed/Expected/Impact/Acceptance sections. It does not run RED; a contested
   expectation routes to `osp-problem-definition`.
4. **Document review is separate from code review.** `osp-doc-review` checks all
   durable documents (SAD, ADR, change-level TRD, PRD, Spec, UX, Plan, Algorithm
   Note, `docs/CONTEXT.md`, both READMEs, docs index) for cross-document
   inconsistency, internal contradiction, document-code conflict, stale
   references, and coverage gaps. It checks that the SAD agrees with the latest
   accepted ADR/decision log (the latest decision wins; a SAD edit alone is not
   a decision) and that every ADR has the mandatory plain-language summary. It
   runs before the architecture decision and again after propagation. The
   reviewer owns it and does not edit documents. `osp-code-review` is unchanged.
5. **Decomposition is a skill.** `osp-decompose` turns an accepted ADR/change
   TRD/SAD views and a parent Spec into child Feature or Bug work items. It
   enforces vertical slices, child sizes T-small/T-medium only, `parent: K<n>`,
   `covers`/`verify` traces, dependency order, a parent child index, and one
   parent branch. It writes child Spec skeletons, not full executable child
   Specs; the child lane completes acceptance details. A pure refactor child is
   forbidden; software refactoring is a separate work item.
6. **Propagation is architect-owned.** `osp-propagate` updates the change-level
   TRD links, the affected SAD views and decision log, ADR links,
   `docs/CONTEXT.md`, README, module map, and docs index, then runs a
   stale-reference sweep. A new decision discovered during propagation becomes
   an ADR first; never a silent change-TRD or SAD edit. The SAD check runs only
   when the SAD version pair moves.
7. **Integrated acceptance is a gate, not a merge.** `osp-integrated-acceptance`
   prepares the parent evidence table, runs the full verification suite, calls
   the Bug baseline `verify` mode, checks the post-propagation document review,
   checks that an architecture-relevant change updated the SAD views and decision
   log and that the change-level TRD/ADR links are current, runs the SAD check
   when the version pair moved, and prepares the merge+accept ticket. The actual
   merge remains with `osp-merge`; the client accepts once.
8. **Child delivery uses a parent-branch mode.** `osp-build` and
   `osp-implement-spec` recognize `parent: K<n>`, commit sequentially on the
   parent branch, run the parent's verification after each child, never create a
   per-child branch or merge, and return the parent to `review`.
9. **No new user entry points.** The five type workflows remain the only menus.
   The new skills are internal and are invoked by the two architecture routes.
   Human touch budgets are unchanged; the new skills add zero client touches.
10. **Scope boundary.** Software refactoring is the second design problem and is
    out of scope here. The parent branch, scan, document review, propagation, and
    integrated acceptance are reusable for a future refactoring item.
11. **Document-system alignment.** The architecture stage writes a change-level
    TRD (`docs/trd/<date>-<change>.md`, `templates/trd-change.md`) and ADR(s)
    with the mandatory plain-language summary; the architect updates the
    affected SAD views and the decision log at write-back. The old project-level
    TRD directory is not used. The architecture skills' output headings are
    aligned with `templates/trd-change.md` and `docs/sad/` in the
    implementation.

## Plain-language summary (mandatory, ≤ 150 words)

This decision gives the two largest work lanes — a big Feature and a big Bug —
one clear owner skill for each stage that used to be prose. A scan proves what
the repository looks like, a baseline keeps the trunk working, a document review
catches contradictions, a decomposition turns one approved design into small
child tasks, a propagation updates the living documents, and an integrated
acceptance proves the whole before merge. All child work stays on one branch,
and the client is asked to decide only at the same points as before. The
architecture documents follow the SAD, ADR, and change-level TRD hierarchy. The
cost is seven more small skills, two skill extensions, and more evidence files;
the benefit is that a large change can be repeated and reviewed without memory
or luck.

## Alternatives considered

- **Extend `osp-code-review` with a design mode** — rejected by the client:
  document review must be separate so it can check every durable document for
  inconsistency and contradiction, not only the diff under review.
- **Extend `osp-create-epics-and-stories`** — rejected: it is PRD/roadmap-driven
  and does not fit an accepted ADR/change TRD/SAD views plus parent Spec, child
  size caps, or a single parent branch.
- **Two scan skills (`scan` + `impact`)** — rejected: the evidence mechanics are
  shared; one skill with two modes avoids duplicated procedure and receipts.
- **Keep the stages as route prose** — rejected: the evidence gates would remain
  non-reproducible and different sessions would apply them differently.
- **Depend on an external repository analyser** — rejected: zero-dependency;
  the scan is agent-executed and evidence-bearing.
- **Per-child branches or worktrees** — rejected: violates the one-parent-branch
  rule and multiplies merge gates.
- **A universal mainline baseline for Feature** — rejected: Feature integrated
  acceptance uses the project's verification suite; the baseline is a Bug
  T-large trunk contract.
- **Let integrated acceptance own merge+accept** — rejected: `osp-merge` owns the
  merge gate and the AM sequences review, merge, and acceptance.
- **Keep the project-level TRD as the architecture authority** — rejected by the
  2026-12-04 SAD ADR: it preserves two competing architecture authorities.
- **Let the SAD be the decision source** — rejected: the SAD is a synthesis; the
  latest accepted ADR wins.
- **Skip document review for the SAD** — rejected: the SAD is the top-level
  architecture truth and must agree with the latest decision.

## Consequences

- Positive: every T-large stage has an explicit owner, inputs, procedure,
  artifact, and gate; scans are evidence-bearing and independent; document
  contradictions are caught before the client decision and after propagation;
  decomposition is reproducible and size-capped; the Bug trunk has a minimal
  baseline contract; the parent branch stays single; the lane's artifacts match
  the SAD/ADR/change-TRD hierarchy and the document review catches
  SAD-vs-decision drift.
- Negative / costs: seven more skill files and two skill extensions; two document
  review passes; a scan subagent cost; route, protocol, help, README, and test
  updates; more artifacts under `.osp/context/scans/`; the ADR decides and the
  SAD synthesizes, so the team must keep both current.
- Follow-ups: implement the seven skills and two extensions under K60; update the
  two route files, the shared protocol, `docs/README.md`, `osp-help`, and tests;
  align the architecture skills' output headings with `templates/trd-change.md`
  and `docs/sad/`; update SAD views 05/06/09 and the decision log at write-back;
  run a tabletop walkthrough of both lanes; keep the SAD at 0.3.1 unless a
  release and run the SAD check only when the version pair moves; rebuild the
  plugin only after the parallel workflow sessions land. Software refactoring is
  the next design problem.

## Amendment (2026-12-05)

The document-system references in this ADR were amended to align with
[ADR 2026-12-04](2026-12-04-sad-as-top-level-architecture.md) and the SAD
decision log. The skill decisions are unchanged. The architecture stage now
writes a change-level TRD and ADRs with the mandatory plain-language summary;
the architect updates the affected SAD views and decision log at write-back. The
old project-level TRD directory is not used.

## Refs

- SAD entry: [docs/sad/index.md](../sad/index.md)
- SAD runtime view: [06_runtime_view.md](../sad/06_runtime_view.md)
- SAD decision log: [09_architecture_decisions.md](../sad/09_architecture_decisions.md)
- SAD decision: [2026-12-04-sad-as-top-level-architecture.md](2026-12-04-sad-as-top-level-architecture.md)
- Decision-support and teaching: [2026-12-03-decision-support-and-teaching-layer.md](2026-12-03-decision-support-and-teaching-layer.md)
- Change TRD template: [templates/trd-change.md](../../templates/trd-change.md)
- ADR template: [templates/adr.md](../../templates/adr.md)
- Feature route: [feature-architecture.md](../../skills/osp-feature/routes/feature-architecture.md)
- Bug route: [bug-architecture.md](../../skills/osp-bug/routes/bug-architecture.md)
- Shared protocol: [protocol.md](../../skills/osp-workflow/protocol.md)
- Feature route ADR: [2026-12-02-feature-route-structure.md](2026-12-02-feature-route-structure.md)
- Bug route ADR: [2026-12-03-bug-route-structure.md](2026-12-03-bug-route-structure.md)
- Review conventions: [2026-12-03-review-pr-commit-conventions.md](2026-12-03-review-pr-commit-conventions.md)
