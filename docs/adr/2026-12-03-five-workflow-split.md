---
id: adr-2026-12-03-five-workflow-split
type: adr
work_item: K49
status: accepted
supersedes: null
owner: am
created: 2026-12-03
---

# ADR: Split OSP Workflow into Five Type Workflows

- Date: 2026-12-03
- Status: accepted
- Deciders: client, AM
- Related: [Feature route structure](2026-12-02-feature-route-structure.md), `skills/osp-workflow/`, `skills/osp-triage/`

## Context

`osp-workflow` is currently a single skill with one generic description ("Use
when starting any structured task") and an internal routing step. The five work
types — feature, bug, experiment, architecture, algorithm — have different
triggers, roles, primary documents, and gates. A single generic entry makes it
hard for the host to select the right workflow from a user request, and it hides
the type-specific stage tables.

`osp-algorithm` already exists as a standalone workflow. Feature has two route
files under `osp-workflow/routes/`. Bug, Experiment, and Architecture have no
workflow entry at all.

A non-deterministic bug is a condition, not a user phrase: the Bug workflow must
be able to spawn an Experiment child. The same is true for a Feature spike and
an Algorithm validation experiment.

## Decision

1. **Five top-level workflows** are the user-facing entries:
   `osp-feature`, `osp-bug`, `osp-experiment`, `osp-architecture`,
   `osp-algorithm`. Each has a distinct trigger description and a type-specific
   stage table or interface.
2. **`osp-workflow` becomes an internal core**, not a user entry. It keeps the
   shared sequence (intake → framing → specify → execute → review → merge →
   accept → writeback) and `protocol.md`. The five workflows reference it.
3. **`osp-triage` owns the routing table** (type → workflow) and the five-signal
   size rubric. Every workflow's first step is `osp-triage`; the trigger selects
   the workflow, and triage records type, family, size, attention budget, and
   `K<n>`.
4. **Feature owns its routes**: `feature-agile.md` and `feature-architecture.md`
   move from `osp-workflow/routes/` to `osp-feature/routes/`.
5. **Experiment is a condition-triggered workflow**: hypothesis testing,
   controlled-variable experiments, and algorithm validation. A non-deterministic
   Bug, a Feature spike, and an Algorithm validation create an Experiment child
   with `parent` and `blocked_by`.
6. **Bug is interface-only in this change**: the contract (repro precondition,
   primary Spec, scope change → Feature, non-deterministic → Experiment child,
   shared gates) lands now; the detailed stage table is owned by a separate
   session.
7. **Experiment and Architecture get basic content**: trigger, high-level stage
   table, primary document, parent/child, and shared-gate references. Their
   detailed design is owned by separate sessions.
8. **Algorithm is integrated, not rewritten**: add the trigger description,
   `osp-triage` first, the shared `protocol.md` reference, and the Experiment
   child rule.
9. **AM menu lists five items**: `FT` Feature, `BG` Bug, `EX` Experiment,
   `AR` Architecture, `AL` Algorithm.
10. **Handoffs use `parent` + `blocked_by`**: Bug → Experiment, Bug → Feature,
    Feature → Experiment (spike), Algorithm → Experiment, Architecture →
    Feature (implementation child). A parent closes only after its children are
    done.

## Consequences

Positive:

- The host can match a user request to a workflow by description, not by a
  generic "structured task" phrase.
- Type-specific stages and documents are visible at the entry.
- The shared protocol and commits stay in one core; no five-way duplication.
- Non-deterministic work has an explicit Experiment path.

Negative:

- `osp-workflow` remains as an internal skill; the user-facing surface has five
  workflows plus the triage/core references.
- The Feature routes and `triage.md` move, so references in roles, docs, and
  tests must be updated.
- The five workflows share a core, so a core change still affects all five.

Risks:

- Ambiguous requests may match two descriptions; `osp-triage` is the final
  classifier and records the type.
- A "Bug" that changes behavior beyond the defect can be mis-routed; the Bug
  contract re-triages to Feature.
- Experiment/Architecture are basic initially; they must be marked as such so
  they are not mistaken for full designs.

## Alternatives considered

- **One dispatcher + five route files**: preserves one entry but keeps the
  generic trigger problem; rejected.
- **Five thin shells that delegate to the core**: gives triggers but duplicates
  the entry layer and hides the type-specific stage tables; rejected.
- **One merged workflow for all five types**: no distinct triggers; rejected.
- **Delete `osp-workflow` entirely**: the shared stages and protocol would have
  to be duplicated or moved; keeping it as an internal core is smaller and
  preserves one source of truth.

## Follow-ups

- Detailed Bug workflow design in a separate session.
- Detailed Experiment workflow design in a separate session.
- Detailed Architecture workflow design in a separate session.
- Update the AM menu, `osp-help`, `docs/README`, tests, and the plugin payload.
- Rebuild the plugin after the other sessions' WIP lands.

## Clarifications and corrections (2026-12-03)

This section is additive. The decisions above stand; the following corrections remove ambiguity and align them with the Bug route decision ([2026-12-03-bug-route-structure](2026-12-03-bug-route-structure.md)).

1. **Trigger vs classifier (Decision 3, Risks).** The host trigger only *nominates* a workflow. The nominated workflow's first step runs `osp-triage`, which records the final type. If triage disagrees with the nomination, the triage type wins and the AM loads the matching workflow; the trigger never overrides triage.
2. **Size rubrics (Decision 3).** "The five-signal size rubric" is not one universal rubric. `osp-triage` owns a Feature rubric and a Bug rubric, each with five signals; Experiment, Architecture, and Algorithm use the generic size until their design sessions land.
3. **Bug interface-only status (Decision 6).** The interface-only state was transitional for the split commit, not a permanent decision. The detailed Bug route is accepted in [2026-12-03-bug-route-structure](2026-12-03-bug-route-structure.md) and implemented under `skills/osp-bug/`.
4. **Repro definition (Decision 6).** "Repro" means a recorded failure signature, not necessarily a deterministic test. A Bug with no recorded signature at all is not a Bug. An intermittent signature creates an Experiment child.
5. **Scope change handoff (Decision 6, Decision 10, Risks).** "Re-triage as a Feature" means *create a Feature child*, not change the Bug's type in place. The Feature child carries `parent=K<bug>` and is `blocked_by` the Bug's scope-change framing decision; the Bug stays `blocked` with the wake condition "Feature child accepted" and closes after that child.
6. **Experiment handoff links (Decision 5, Decision 10).** The Experiment child carries `parent=K<parent>` and `blocked_by=K<parent>` (or the parent's protocol approval, for an Algorithm). The parent's `blocked` status is a wake-condition wait, not a reverse `blocked_by` link. The parent closes only after all children are done.
7. **AM menu (Decision 9).** "Five items" means five *workflow* items (FT/BG/EX/AR/AL). The operational items (TR/AT/DP/MG/WD) remain in the same menu.
8. **Handoff direction (Decision 10).** Use this table; the left item is the parent, the right item is the child:

| Parent | Child | Child `parent` | Child `blocked_by` | Parent closure |
|---|---|---|---|---|
| Bug | Experiment | `K<bug>` | `K<bug>` | after the Experiment and the Bug fix are done |
| Bug | Feature | `K<bug>` | the Bug's scope-change framing decision | after the Feature child is accepted |
| Bug | Architecture (3-failure escalation) | `K<bug>` | the diagnosis record | after the ADR is accepted and the fix lands |
| Feature | Experiment (spike) | `K<feature>` | the Feature's spike decision | after the child and the parent delivery |
| Algorithm | Experiment | `K<algorithm>` | the parent's protocol approval | after every child is done |
| Architecture | Feature (implementation) | `K<architecture>` | the accepted ADR | after the child is accepted |

The Bug → Architecture row is added by [2026-12-03-bug-debug-discipline](2026-12-03-bug-debug-discipline.md).

9. **Follow-up status.** The "Detailed Bug workflow design in a separate session" follow-up is delivered by [2026-12-03-bug-route-structure](2026-12-03-bug-route-structure.md) and its implementation Spec; the Experiment and Architecture follow-ups remain open.
