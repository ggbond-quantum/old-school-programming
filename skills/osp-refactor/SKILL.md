---
name: osp-refactor
description: '[Design & refactoring] Run a Refactor work item: a behavior-preserving structural change with a named target, a behavior baseline, and expand-contract batches. Use when the client asks to restructure, deepen, split, merge, rename, or remove internal code without changing public behavior. Not for new behavior (osp-feature), a defect (osp-bug), a decision with no code (osp-architecture), or a hypothesis (osp-experiment).'
---

# OSP Refactor

## Overview

Refactor is one of the seven user-facing workflows. It is delivery work: the
public behavior must not change, while the internal structure reaches a named
target.
It is always a separate work item; Feature and Bug may link it, but never absorb
it.

A refactor keeps public interfaces, persisted data formats, CLI/API responses,
and observable side effects unchanged. A behavior change is a Feature; a
defect is a Bug; a public API/schema/dependency migration or a decision with no
code is Architecture.

## First step

Run `/osp-triage` to record type `refactor`, family `delivery`, size, decision
class, attention budget, links, and capabilities, and to create `K<n>`. The
architect leads framing and target design; pm co-writes the Spec.

## Size route

| Size | Lane | Notes |
|---|---|---|
| T-small | `routes/refactor-agile.md` | Compressed inventory and target; one batched checkpoint |
| T-medium | `routes/refactor-agile.md` | Targeted scan, target design, two checkpoints |
| T-large | `routes/refactor-architecture.md` | Full scan, behavior baseline, target design, doc review, target decision, expand-contract tickets, integrated acceptance |

The five-signal rubric lives in `../osp-triage/triage.md`: behavior risk, blast
radius, seam/interface change, reversibility, and test/characterization gap.

## Contract

- **Behavior preserved.** The behavior contract covers public interfaces,
  persisted data formats, CLI/API responses, and observable side effects.
  Tests may move to a new seam, but public-behavior assertions must not change.
- **Eight-section Spec.** The primary document is a Refactor Spec at
  `docs/specs/<date>-refactor-<slug>.md` from `templates/spec/refactor-spec.md`:
  goal/non-goals, behavior contract, current inventory, target structure, batch
  plan, baseline evidence, acceptance criteria, review/write-back. Missing a
  section means not ready.
- **Impact inventory.** With the Serena MCP installed, load
  `skills/serena/SKILL.md` and use `find_referencing_symbols` and
  `find_implementations` to inventory callers before the baseline; optional,
  fallback file reads + grep.
- **Baseline before structure.** `osp-baseline` mode `refactor` records the
  full suite, public behavior, characterization tests, and golden paths. The
  baseline stays green after every batch and at acceptance. A red baseline
  blocks the refactor; fix the red through a Bug first.
- **Target design.** `osp-codebase-design` and, for T-large,
  `osp-architecture-design` define the target module/seam, the deletion test,
  and the batch plan. A one-way target gets an ADR and a target ticket.
- **Expand-contract.** Mandatory when a seam has more than one caller or a
  widely used internal API: expand, migrate callers in batches, contract. A
  single-caller local refactor may replace directly. No second integration
  branch; every batch keeps the baseline green.
- **One parent branch.** A T-large refactor is one Spec with tickets, run by
  `osp-implement-spec` in refactor mode on the parent branch. No child Ks, no
  per-ticket merge.
- **Review and acceptance.** `osp-code-review` refactor lens plus
  `osp-doc-review` for the Spec/change TRD/ADR/SAD; `osp-integrated-acceptance`
  refactor mode checks tickets, baseline verify, and the structure goal. The
  client accepts the target and the result.
- **Shared gates.** `../osp-workflow/protocol.md` — commit requests, worklog,
  review, branch, merge/accept, and handoff.

## Boundaries

- No behavior change; use `osp-feature` when the contract changes.
- No defect reproduction; use `osp-bug`.
- No standalone decision; use `osp-architecture`.
- No child Ks and no pure refactor child under a Feature/Bug parent.
- No drive-by refactor inside a Feature/Bug commit; link a standalone item.
- No Handoff section; external routing belongs to the role preflight and
  `.osp/capabilities.md`.
