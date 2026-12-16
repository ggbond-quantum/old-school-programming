# OSP Help

Use this guide when the user explicitly asks how to use OSP, which workflow to
choose, or where to start. It does not read project state.
Answer in the user's language; keep menu codes and command names unchanged.
Plain words first; explain a term only when needed. Do not list roles or skills.

## How to start

OSP has four user-facing workflows, all starting with `/osp-triage`, which
classifies the request and creates a work item. The shared contracts live in
`skills/osp-workflow/` (`protocol.md` and its sibling theme files) — the
engine's documentation, not a separate choice.

Two teaching reviews sit beside the workflows: Architecture and Algorithm.
They create no work items; they review one artifact and return concrete
improvements. No `.osp/` yet? Run `/osp-init` first.

## The four workflows

| Workflow (menu code) | Use it when | Don't use it when | First step | What you decide |
|---|---|---|---|---|
| **Feature** [FT] | New or changed product behavior. | Broken behavior (Bug) or evidence-only work (Experiment). T-large uses the refactor lane internally. | `/osp-triage`, then confirm the problem and what done means. | Problem, done criteria, acceptance. |
| **Bug** [BG] | Existing behavior is wrong and reproducible. | New behavior (Feature) or an unreproducible cause (diagnostic Experiment). T-large uses the refactor lane internally. | `/osp-triage`; OSP records a reproduction before fixing. | Observed problem, fix acceptance. |
| **Experiment** [EX] | Evidence: diagnose a non-deterministic bug, validate a hypothesis, compare candidates; no product code. | Production behavior (Feature) or a reproducible fix (Bug). | `/osp-triage`; for a validation, OSP agrees the test plan with you before running. | Metric and test plan (validation); finding (diagnostic). |
| **MVP** [MV] | First product from an empty repository: no runnable code or architecture document. | Code already exists (Feature) or something is broken (Bug). | `/osp-triage`, then confirm the product, its smallest scope, and the architecture. | Product problem, scope and metric, technical choices, acceptance. |

## The two teaching reviews

| Review (entry) | Use it when | Don't use it when | What you provide | What you get |
|---|---|---|---|---|
| **Architecture** [CA] | You have architecture diagrams and want a critique. | You need a binding decision or a code change. | At least one diagram: an image, or Mermaid/PlantUML/C4 source. | A 12-dimension review and three to five concrete improvements. |
| **Algorithm** [AL] | You have algorithm pseudocode and want a critique. | You need an experiment run or an implementation. | Pseudocode plus a one-line problem statement. | A 10-dimension review with correctness and complexity. |

## If you are not sure

Describe your situation in one sentence; OSP will classify it. "Where am I /
what's next" → `/osp-status`; "why did this happen / explain again" →
`/osp-why`.

For details, read `docs/sad/06_runtime_view.md` (the four lifecycles) and the
matching skill: `skills/osp-feature/SKILL.md`, `skills/osp-bug/SKILL.md`,
`skills/osp-experiment/SKILL.md`, `skills/osp-mvp/SKILL.md`; the reviews are
`skills/osp-architecture/SKILL.md` and `skills/osp-algorithm/SKILL.md`. Never
invent a workflow or a menu code outside this list.

## Procedure

1. General request: render "How to start", both tables, and the pointers in
   the user's language.
2. One workflow: keep its row and expand it from the matching
   `skills/osp-*/SKILL.md`, in plain language.
3. "Where am I / what next" → `/osp-status` (never read `.osp/` yourself);
   "why" / "explain again" → `/osp-why`.

## Boundaries

- No `.osp/` state reading (`/osp-status`) and no block explanations
  (`/osp-why`).
- No role or skill catalog; no implementation or file edits; no workflow
  outside the four; no invented menu code.