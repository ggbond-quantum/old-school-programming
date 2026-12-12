---
name: osp-help
description: 'Explain how to use OSP: the six user-facing workflows — Feature, Bug, Experiment, Architecture, Algorithm, and MVP — with when to use each, when not to, the first step, and what the user decides. Use when the user explicitly asks how to use OSP, which workflow to choose, or where to start. This skill does not read project state and does not list roles or skills.'
---

# OSP Help

Answer in the user's language. Keep menu codes and command names unchanged. Use
plain words first; explain a term only when it is needed. Do not list roles or
skills.

## How to start

OSP has six user-facing workflows. All six start with `/osp-triage`, which
classifies the request and creates a work item. The shared contracts behind
them live in `skills/osp-workflow/protocol.md`; that directory is the engine's
documentation, not a separate choice.

In every workflow, OSP first confirms the problem and what "done" means, then
works in small steps and shows you proof that each step works, then asks you for
the decision or acceptance that workflow needs. If this project has no `.osp/`
yet, run `/osp-init` first.

## The six workflows

| Workflow (menu code) | Use it when | Don't use it when | First step | What you decide |
|---|---|---|---|---|
| **Feature** [FT] | You want a new or changed product behavior: a capability, a flow, or a visible result. | Something existing is broken (Bug), or you need evidence rather than product code (Experiment). A T-large Feature uses the refactor lane internally. | `/osp-triage`, then confirm the problem and what done means. | What problem to solve, what counts as done, and the final acceptance. |
| **Bug** [BG] | Existing behavior is wrong and you can reproduce it: a defect, a regression, a crash, or a wrong result. | You want new or changed behavior (Feature), or the cause is not reproducible yet (a separate diagnostic Experiment). A T-large Bug uses the refactor lane internally. | `/osp-triage`; OSP records a reproduction before fixing. | The observed problem and the fix acceptance. |
| **Experiment** [EX] | You need evidence for a question: diagnose a non-deterministic bug, validate a hypothesis, or compare candidates; no product code. | You want production behavior (Feature), a reproducible fix (Bug), or a metric-driven algorithm comparison (Algorithm). | `/osp-triage`; for a validation, OSP agrees the test plan with you before running. | The metric and test plan (validation), or confirm the finding (diagnostic). |
| **Architecture** [AR] | You need a standalone structural decision: module boundaries, a migration shape, or a public contract, with no product feature. | The work delivers product behavior (Feature) or is part of a specific Feature/Bug that has its own T-large lane. | `/osp-triage`; OSP writes a decision record with a plain-language summary. | The architecture decision itself. |
| **Algorithm** [AL] | You want to formalize a problem, define a metric, compare candidates, and prove the result with experiments. | You only need one hypothesis tested (Experiment), or you want production feature work (Feature). | `/osp-triage`; OSP formalizes the problem before asking you to approve the metric. | The metric, the test plan, and the final conclusion. |
| **MVP** [MV] | You want to build a first product from an empty repository: no runnable code and no architecture document yet. | Code already exists (Feature), something is broken (Bug), or you need a standalone decision (Architecture). | `/osp-triage`, then confirm the product, its smallest scope, and the architecture. | The product problem, the MVP scope and success metric, the key technical choices, and the final acceptance. |

## If you are not sure

Describe your situation in one sentence; OSP will classify it. For "where am I /
what's next", use `/osp-status`. For "why did this happen / explain again", use
`/osp-why`.

For details, read `docs/sad/06_runtime_view.md` (the six lifecycles) and the
matching workflow skill: `skills/osp-feature/SKILL.md`,
`skills/osp-bug/SKILL.md`, `skills/osp-experiment/SKILL.md`,
`skills/osp-architecture/SKILL.md`, `skills/osp-algorithm/SKILL.md`,
`skills/osp-mvp/SKILL.md`. Never invent a workflow or a menu code outside this
list.

## Procedure

1. For the general request, render "How to start", the six-row table, and the
   pointers in the user's language.
2. For a question about one workflow, keep the row's answer and expand it from
   the matching `skills/osp-*/SKILL.md`; stay in plain language.
3. For "where am I / what next", point to `/osp-status`; do not read `.osp/`
   yourself.
4. For "why" or "explain again", point to `/osp-why`.
5. Never add a workflow outside the six, a role catalog, a skill catalog, or an
   invented menu code.

## Boundaries

- No `.osp/` state reading; `/osp-status` owns that.
- No step or block explanations; `/osp-why` owns that.
- No role or skill catalog; the six workflows are the answer.
- No implementation or file edits.
- No workflow outside the six or invented menu code.
