---
id: spec-<yyyy-mm-dd>-refactor-<title-slug>
type: spec
work_item: <K<n>>
status: draft
supersedes: null
owner: architect
created: <yyyy-mm-dd>
---

<!--
Template: Refactor Spec | one work item | behavior-preserving only.
A missing behavior contract, target, batch plan, or baseline means not ready.
Do not use this template for a behavior change (Feature) or a defect (Bug).
-->

# Refactor Spec: <title>

- Date: <yyyy-mm-dd>
- Status: draft | active | satisfied
- Related ADR(s): <docs/adr/... or none>
- Related change TRD: <docs/trd/... or none>

## Goal and non-goals

<What structural outcome this refactor must reach, and what is explicitly out of
scope. Name the target module/seam and the problem it solves.>

## Behavior contract

<What must not change: public interfaces, persisted data formats, CLI/API
responses, observable side effects. Include the exact tests or commands that
prove it. Performance is included only when the goal names a budget.>

## Current inventory

<Modules, callers, coupling, test coverage, and friction points. Every
architectural assertion carries `file:line` evidence.>

## Target structure

<The target module/seam map, allowed dependencies, data ownership, and the
deletion test. State what gets deeper, what gets smaller, and what is removed.>

## Batch plan

| Batch | Kind (expand / migrate / contract) | Change | Baseline check | Rollback |
|---|---|---|---|---|
| <n> | <kind> | <what moves> | <command/observation> | <revert or old path> |

<State whether expand-contract is mandatory (multi-caller seam or widely used
internal API) or direct replacement is safe (single caller).>

## Baseline evidence

<The baseline record: full suite, public-behavior characterization tests, golden
paths, and the before/after results. A red baseline blocks the refactor.>

## Acceptance criteria

- [ ] Public behavior is unchanged; the behavior-contract evidence is green.
- [ ] The target structure is reached; the deletion test passes.
- [ ] The diff is structural only: no behavior change, defect fix, or new
      dependency.
- [ ] Every batch kept the baseline green; the rollback is recorded.
- [ ] The refactor lens and document review have no open Blocker/High.

## Review and write-back

<Reviewer verdict and worklog path. New decision -> ADR; architecture change ->
SAD views/change TRD; docs index rebuild; structure refresh with `/osp-init`.>

## Out of scope

<Behavior changes, public API/schema/data migrations, or defect fixes that belong
to Feature, Architecture, or Bug.>
