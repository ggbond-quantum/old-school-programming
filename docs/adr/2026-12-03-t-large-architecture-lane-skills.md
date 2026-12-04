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
- Status: accepted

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
- ADR/TRD/UX/domain/codebase design review;
- parent-to-child decomposition;
- propagation;
- integrated acceptance.

Bug framing is also prose plus `templates/bug-spec.md`. These stages carry the
evidence that makes a T-large change safe: a scan that proves the architecture
claims, a baseline that keeps the trunk green, a document review that catches
contradictions, a decomposition that produces executable child work, a
propagation that leaves living documents consistent, and an integrated
acceptance that proves the parent.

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
   durable documents (ADR, TRD, PRD, Spec, UX, Plan, Algorithm Note,
   `docs/CONTEXT.md`, both READMEs, docs index) for cross-document
   inconsistency, internal contradiction, document-code conflict, stale
   references, and coverage gaps. It runs before the architecture decision and
   again after propagation. The reviewer owns it and does not edit documents.
   `osp-code-review` is unchanged.
5. **Decomposition is a skill.** `osp-decompose` turns an accepted ADR/TRD and a
   parent Spec into child Feature or Bug work items. It enforces vertical slices,
   child sizes T-small/T-medium only, `parent: K<n>`, `covers`/`verify` traces,
   dependency order, a parent child index, and one parent branch. It writes child
   Spec skeletons, not full executable child Specs; the child lane completes
   acceptance details. A pure refactor child is forbidden; software refactoring
   is a separate work item.
6. **Propagation is architect-owned.** `osp-propagate` updates the TRD, ADR
   links, `docs/CONTEXT.md`, README, module map, and docs index, then runs a
   stale-reference sweep. A new decision discovered during propagation becomes
   an ADR, never a silent TRD edit.
7. **Integrated acceptance is a gate, not a merge.** `osp-integrated-acceptance`
   prepares the parent evidence table, runs the full verification suite, calls
   the Bug baseline `verify` mode, checks the post-propagation document review,
   and prepares the merge+accept ticket. The actual merge remains with
   `osp-merge`; the client accepts once.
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

## Alternatives considered

- **Extend `osp-code-review` with a design mode** — rejected by the client:
  document review must be separate so it can check every durable document for
  inconsistency and contradiction, not only the diff under review.
- **Extend `osp-create-epics-and-stories`** — rejected: it is PRD/roadmap-driven
  and does not fit an accepted ADR/TRD plus parent Spec, child size caps, or a
  single parent branch.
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

## Consequences

- Positive: every T-large stage has an explicit owner, inputs, procedure,
  artifact, and gate; scans are evidence-bearing and independent; document
  contradictions are caught before the client decision and after propagation;
  decomposition is reproducible and size-capped; the Bug trunk has a minimal
  baseline contract; the parent branch stays single.
- Negative / costs: seven more skill files and two skill extensions; two document
  review passes; a scan subagent cost; route, protocol, help, README, and test
  updates; more artifacts under `.osp/context/scans/`.
- Follow-ups: write the design Spec (K57), produce the implementation plan, add
  the seven skills and the two extensions, update the two route files and the
  shared protocol, update `docs/README.md`, `osp-help`, and tests, run a tabletop
  walkthrough of both lanes, and rebuild the plugin only after the parallel
  workflow sessions land. Software refactoring is the next design problem.

## Refs

- Feature route: [feature-architecture.md](../../skills/osp-feature/routes/feature-architecture.md)
- Bug route: [bug-architecture.md](../../skills/osp-bug/routes/bug-architecture.md)
- Shared protocol: [protocol.md](../../skills/osp-workflow/protocol.md)
- Feature route ADR: [2026-12-02-feature-route-structure.md](2026-12-02-feature-route-structure.md)
- Bug route ADR: [2026-12-03-bug-route-structure.md](2026-12-03-bug-route-structure.md)
- Review conventions: [2026-12-03-review-pr-commit-conventions.md](2026-12-03-review-pr-commit-conventions.md)
