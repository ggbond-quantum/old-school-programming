---
id: adr-2026-12-05-refactor-as-sixth-workflow
type: adr
work_item: K69
status: accepted
supersedes: null
owner: architect
created: 2026-12-05
---

# ADR: Refactor as the sixth OSP workflow

- Date: 2026-12-05
- Status: accepted; amends the five-type count in the 2026-12-03 workflow split

## Context

The five-workflow split made Feature, Bug, Experiment, Architecture, and
Algorithm user-facing entries. Refactoring currently has no home: a Bug fix
must not absorb drive-by refactors, a Feature must not pretend a
behavior-preserving change is new product behavior, and `osp-architecture` is a
decision-only workflow that explicitly does not change code. The T-large lane
ADR already reserved software refactoring as a separate work item and told
`osp-decompose` to reject pure refactor children.

A refactor is delivery work with a different acceptance contract: the public
behavior must not change, while the internal structure must meet a named
target. It needs its own type, primary document, evidence baseline, review
lens, and route; it can then reuse the scan, document review, propagation, and
integrated-acceptance machinery built for the T-large lanes.

Constraints: one parent branch, sequential commits, one merge; no server,
database, console, terminal CLI, worktree, or PR dependency; markdown state
under `.osp/`; beginner-friendly decisions; no new document type.

## Decision

1. **A sixth user-facing workflow.** Add type `refactor`, family `delivery`,
   entry `osp-refactor`, menu `RF`, and lanes `refactor-agile.md` (T-small /
   T-medium) and `refactor-architecture.md` (T-large). The five existing types
   remain; this ADR amends only the type count in the five-workflow split.
2. **Pure behavior preservation.** A refactor keeps public interfaces,
   persisted data formats, CLI/API responses, and observable side effects
   unchanged. A behavior change is a Feature; a defect is a Bug; a public
   API/schema/dependency migration or a decision with no code is Architecture.
3. **Three tiers and two lanes.** A refactor-specific five-signal rubric decides
   the tier: behavior risk, blast radius, seam/interface change, reversibility,
   and test/characterization gap. Any large signal makes it T-large; any medium
   signal makes it T-medium; otherwise T-small. Re-grade at intake, after
   inventory/scan, after target design, and after the first batch.
4. **Primary document and decisions.** The primary document is a Refactor Spec
   (`type: spec`, `docs/specs/<date>-refactor-<slug>.md`) with eight fixed
   sections: goal/non-goals, behavior contract, current inventory, target
   structure, batch plan, baseline evidence, acceptance criteria, and
   review/write-back. A non-trivial or T-large change adds a change-level TRD;
   a one-way-door target adds an ADR with the mandatory plain-language summary.
   No new document type.
5. **Human touches.** T-small: one batched target+accept checkpoint. T-medium:
   target confirmation plus merge+accept. T-large: goal/target confirmation,
   an independent target ticket when the target is a one-way door, and
   merge+accept; 2-3 touches. The architect leads framing and target design;
   the r-analyst co-writes the Spec and acceptance criteria.
6. **One Spec with expand-contract tickets.** A T-large refactor is one parent
   Refactor Spec with expand -> migrate -> contract tickets, executed by
   `osp-implement-spec` in refactor mode on the parent branch. It does not split
   into child Ks. `osp-decompose` keeps its "no pure refactor child" rule for
   Feature/Bug parents; a Feature or Bug links a standalone refactor through
   `blocked_by` or `informed_by`.
7. **Reuse and extend the evidence machinery.** `osp-baseline` gains a
   `refactor` mode (behavior contract, full suite, characterization tests,
   golden paths); `osp-build` and `osp-implement-spec` gain a `refactor` mode
   (baseline before/after, structure-only diff, no new-behavior RED);
   `osp-code-review` gains a refactor lens (behavior preserved, structure goal,
   no drive-by behavior change, rollback); `osp-integrated-acceptance` gains a
   refactor mode (tickets instead of children, behavior baseline verify,
   structure-goal evidence); `osp-architecture-scan`, `osp-doc-review`, and
   `osp-propagate` are reused unchanged.
8. **Behavior evidence.** Public-behavior characterization tests stay in the
   product test suite; internal probes may be temporary with their evidence
   recorded in the Spec. Tests may move to the new seam, but assertions about
   public behavior must not change. Performance is checked only when the goal
   names it. Expand-contract is mandatory when a seam has more than one caller
   or a widely used internal API; single-caller local refactors may replace
   directly, keeping the baseline green.
9. **Review and acceptance.** The reviewer checks behavior preservation,
   structure-goal attainment, scope discipline, and rollback; the client
   accepts the target and the result. The refactor never changes user-visible
   behavior to make acceptance easier.
10. **Documentation and decision record.** The SAD gains the sixth type, the
    lifecycle, and the budget; the SAD decision log adds this ADR. The old
    five-workflow ADR remains historical; this ADR is the current decision for
    the type count.

## Plain-language summary (mandatory, ≤ 150 words)

Refactoring is currently squeezed into Feature, Bug, or Architecture, and none
of them fits: a refactor must change the code's shape without changing what
users or callers observe. This decision adds a sixth workflow for that job. The
client confirms the structural goal and accepts the result; the architect leads
the target design; the r-analyst keeps the acceptance precise. Small refactors
need one checkpoint, medium two, and large two or three. Large refactors use one
Spec and a sequence of expand, migrate, and contract batches on one branch, with
a behavior baseline kept green throughout. The evidence machinery already built
for large Feature and Bug work is reused, so the cost is one new workflow, two
routes, and a few modes on existing skills, not a second toolchain.

## Alternatives considered

- **Keep refactoring inside Feature/Bug** — rejected: it breaks the behavior
  acceptance contract and encourages drive-by scope creep.
- **Use `osp-architecture` with a delivery lane** — rejected: Architecture is a
  no-code decision workflow with an ADR primary document; mixing delivery
  breaks the decision/delivery family split.
- **A Feature subtype with `behavior: preserve`** — rejected: it adds product
  and UX ceremony and the wrong acceptance question.
- **A new execution skill** — rejected: the existing Spec routing, plan,
  verification, review, and parent-branch mode are reusable; only the loop
  semantics change.
- **Split T-large refactors into child Ks** — rejected: it adds a child type and
  board/acceptance layers; one Spec with tickets is enough.
- **Require expand-contract for every refactor** — rejected: it is overhead for
  single-caller local changes; the seam-usage test decides.
- **Edit the five-workflow ADR in place** — rejected: accepted decisions are
  not rewritten; this ADR amends the count and the old one stays historical.

## Consequences

- Positive: refactoring has an explicit type, evidence contract, review lens,
  and acceptance path; Feature/Bug scope stays clean; the T-large machinery is
  reused; behavior preservation is visible to the client and reviewer.
- Negative / costs: a sixth workflow and menu; two routes and a template; modes
  on `osp-baseline`, `osp-build`, `osp-implement-spec`, `osp-code-review`, and
  `osp-integrated-acceptance`; the triage, SAD, docs, and tests must be updated;
  characterization tests can add work when coverage is thin.
- Follow-ups: implement the workflow and modes, update `osp-triage`, the SAD,
  `docs/README.md`, `osp-help`, roles, and tests; run a tabletop of both lanes;
  rebuild the plugin only after the parallel workflow sessions land.

## Refs

- Five-workflow split: [2026-12-03-five-workflow-split.md](2026-12-03-five-workflow-split.md)
- T-large lane ADR: [2026-12-03-t-large-architecture-lane-skills.md](2026-12-03-t-large-architecture-lane-skills.md)
- SAD: [index.md](../sad/index.md)
- SAD runtime view: [06_runtime_view.md](../sad/06_runtime_view.md)
- SAD decision log: [09_architecture_decisions.md](../sad/09_architecture_decisions.md)
- Refactor design Spec: [2026-12-05-refactor-workflow-design.md](../specs/2026-12-05-refactor-workflow-design.md)
