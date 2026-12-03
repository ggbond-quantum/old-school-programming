---
id: adr-2026-12-03-bug-route-structure
type: adr
work_item: K50
status: accepted
supersedes: null
owner: am
created: 2026-12-03
---

# ADR: Bug route structure — two lanes, repro-first, explicit handoffs

- Date: 2026-12-03
- Status: accepted

## Context

The five-workflow split ([2026-12-03-five-workflow-split](2026-12-03-five-workflow-split.md)) made `osp-bug` a user-facing entry with an interface-only contract and deferred the detailed stage table to this session. The top-level TRD defines the Bug lifecycle as intake → framing → RED (reproduce) → fix → GREEN (regression) → review → accept → writeback → close: a delivery/evidence work item with a reviewer evidence gate and a client value gate.

A Bug differs from a Feature in three ways the Feature route cannot absorb. First, the expected behavior already exists; framing checks a deviation and its source, not a new product scope. Second, the evidence is a reproduction: a failing test or a recorded failure signature must exist before the fix, and the regression test stays. Third, the defect may be intermittent, or it may reveal that the documented design is wrong; that calls for an Experiment child or an architecture rework rather than a bigger Spec.

Constraints: one AM entry, the shared `osp-workflow/protocol.md` gates, local branches only, one merge per parent, no server or CLI, and 2–3 human touches for T-small/T-medium Bugs.

## Decision

1. **Two lanes under `osp-bug/routes/`.** `bug-agile.md` covers T-small and T-medium; `bug-architecture.md` covers T-large. `osp-bug/SKILL.md` is the full workflow entry (trigger, triage-first, contract, size route, handoffs); route files own the stage tables and AM checklists. Shared gates stay in `osp-workflow/protocol.md`.
2. **Dual rating.** Severity P0/P1/P2 drives urgency and interruption; size T-small/T-medium/T-large drives ceremony. P0 = red mainline/build, data loss or corruption, security, gate offline. The five-signal Bug rubric (deviation source, root-cause locality, blast radius, fix reversibility, reproducibility) lives in `osp-triage/triage.md` beside the Feature rubric; grade up when in doubt. Re-grade at intake, after framing, after RED root cause (and after impact analysis for T-large), and at child decomposition. A child Bug cannot be T-large.
3. **Framing.** Six items: observed behavior, expected behavior, expectation source (PRD/TRD/Spec/contract/client confirmation), affected modules, acceptance (observed behavior gone and regression retained), and severity. The r-analyst owns it; the client confirms once; at most one clarification round. `osp-problem-definition` is invoked only when the expectation is contested or the scope is ambiguous. T-small batches the client confirmation into the merge+accept checkpoint.
4. **Reproduction contract.** RED is a failing automated test when a test surface exists; otherwise a deterministic reproduction script with captured output. A non-deterministic failure requires an N-run failure signature or instrumentation evidence. A Bug with no recorded failure signature at all is not a Bug: return to problem definition or triage it as a Feature. An intermittent signature creates an Experiment child (`osp-experiment`, `parent=K<bug>`, `blocked_by=K<bug>`); the Bug stays `blocked` with the wake condition "Experiment returns a cause or a deterministic signature", then resumes RED.
5. **Bug Spec.** T-medium/T-large use `templates/bug-spec.md` (`type: spec`; no new artifact type) with Observed vs expected, Impact, Reproduction, Root cause, Fix scope, Regression, and (T-large only) Mainline baseline. Root cause is written before GREEN. T-small uses `.osp/plan.md` as its primary document and records the RED evidence and a one-line root cause.
6. **Scope discipline.** A fix commit contains only the root-cause files, the regression test, and necessary writeback. Adjacent defects become new Bug items linked `informed_by`; refactors become separate Feature or Architecture items. A duplicate links `informed_by` the canonical Bug and closes with `duplicate-of K<n>`; an invalid report closes with a reason and, if a change is wanted, creates a Feature child.
7. **Review.** Every tier gets a reviewer evidence check: RED failed before, GREEN passes, the test exercises the root cause, and no unrelated files. Deep code review is mandatory only for cross-module, public-interface, security, or data-loss changes. The AM never signs the Bug evidence gate.
8. **T-large lane.** intake → framing → targeted impact analysis (`.osp/context/scans/K<n>-impact.md`: modules, data pipelines, blast radius, `file:line`) → minimal mainline baseline (build, critical entry smoke, core pipeline golden path, recorded in the parent Spec) → mandatory full-repo scan (`.osp/context/scans/K<n>-architecture-scan.md`) → ADR/TRD via the architecture design skills → review → client decision → decomposition into child Bugs only (T-small/T-medium) → child delivery → propagation → integrated acceptance → writeback/close. One parent branch; the baseline must stay green after every child and at integrated acceptance.
9. **P0 containment.** When the mainline is already red, a revert or fix-forward containment merge is allowed without RED for the revert; re-landing the fix still requires RED → GREEN, and review/acceptance are never skipped. The containment merge is the only exception to "one merge per parent" and counts against the T-large budget.
10. **Handoffs.** A scope change creates a Feature child (`parent=K<bug>`, `blocked_by` the Bug's scope-change framing decision); the Bug type never changes in place, the Bug stays `blocked` with the wake condition "Feature child accepted", and closes after the child. A non-deterministic Bug creates an Experiment child as in decision 4. A derived defect during a fix is a new Bug linked `informed_by`, outside the fix scope.
11. **Branch, batching, budget.** `fix/K<n>-<slug>`; T-large keeps one parent branch with sequential child commits and one merge; up to three T-small Bugs in the same subsystem may share one merge+accept checkpoint. Merge and acceptance share one ticket. The Bug budget is 2–3 human touches for T-small/T-medium and 3–4 for T-large (framing + optional P0 containment + decision + merge/accept).
12. **Execution skills.** `osp-tdd` is the RED/GREEN instrument at every tier; `osp-build` is used only for a multi-step T-large child. The smallest-fix rule forbids a full build plan for an ordinary Bug.

## Alternatives considered

- **One Bug route with conditional prose** — rejected: it recreates the generic-entry problem the five-workflow split fixed; the T-large stages would be invisible.
- **Change the Bug type in place to Feature or Architecture** — rejected: violates one work item, one type, and loses the defect's acceptance history.
- **A separate containment Bug item for P0** — rejected: the mainline baseline plus the explicit containment exception keeps one parent, one item, and one closure account.
- **`osp-problem-definition` for every Bug** — rejected: a deviation check is not an open problem exploration; it would inflate human touches beyond the budget.
- **The AM signs evidence when review is skipped** — rejected: reproduction evidence is the reason the Bug route exists; it must be independently checked.
- **One unified size rubric for all types** — rejected: Bug sizing depends on root-cause locality and reproducibility, which the Feature signals do not capture.
- **Send T-large Bugs to `osp-architecture`** — rejected: the defect's acceptance still belongs to the Bug; the architecture lane is internal, as it is for a T-large Feature.

## Consequences

- Positive: each Bug tier has an explicit stage table; reproduction, root cause, and regression are mandatory evidence; non-deterministic and scope-change work has named handoffs; the T-large lane keeps a minimal mainline baseline and one merge.
- Negative / costs: more skill files; the Bug route needs its own Spec template; a Bug can stay open while a Feature child ships; a P0 T-large can reach four human touches.
- Follow-ups: update `osp-triage` (rubric, budget, routing conditions), `osp-workflow/protocol.md` (Bug tiers, review, branch, handoffs, done gate), TRD 01/02/05, `docs/README.md`, `osp-help`, and tests. The plugin rebuild is deferred until the other workflow sessions' WIP lands. Implementation is tracked by the Bug route Spec.

## Refs

- Five-workflow split: [2026-12-03-five-workflow-split.md](2026-12-03-five-workflow-split.md)
- Feature route structure: [2026-12-02-feature-route-structure.md](2026-12-02-feature-route-structure.md)
- TRD object model: [01-object-model.md](../trd/2026-12-02-super-agent-workflow/01-object-model.md)
- TRD lifecycle and gates: [02-lifecycle-and-gates.md](../trd/2026-12-02-super-agent-workflow/02-lifecycle-and-gates.md)
- TRD file contracts: [05-state-layout-and-file-contracts.md](../trd/2026-12-02-super-agent-workflow/05-state-layout-and-file-contracts.md)
