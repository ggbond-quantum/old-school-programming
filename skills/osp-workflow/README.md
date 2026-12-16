# OSP shared-contract directory (not a skill)

This directory is the shared-contract home for the four type workflows
(`osp-feature`, `osp-bug`, `osp-experiment`, `osp-mvp`). It is **not a registered
skill and has no user trigger**; the workflow skills and routes load these
files by path ([ADR 2026-12-11](../../docs/adr/2026-12-11-demote-osp-workflow-to-contract-directory.md)).
One contract theme per file
([ADR 2026-12-16](../../docs/adr/2026-12-16-osp-workflow-theme-reorganization.md)).

`osp-attention` and `osp-watchdog` are registered skills (K107); their complete
contracts live in `skills/osp-attention/references/` and
`skills/osp-watchdog/references/`. This directory owns the shared protocol
documents and the remaining internal contract, `osp-worklog.md`.

## Files

| File | Owns | Read by |
|---|---|---|
| `README.md` | This index: the file table and the ownership map | Anyone navigating the directory |
| `protocol.md` | The shared stage pipeline (0-15), merge and accept, writeback and close, the done gate and parent rule; pointers to the sibling theme files and the type owners | The four workflow SKILL.md files and every `routes/*.md` |
| `dispatch.md` | Task handoff and dispatch: the Orca adapter (placement self-check, AM -> PM and PM -> specialist handoffs, events/triggers, prohibitions), stage handoff, stage convergence and handoff budget, the lead-role assignment table, worker order, presentation assignment, triggers/threads/channels, size-history route switching, and the dispatch execution mechanics (brief builder, Orca command shapes, worker writeback, monitoring, parallel limits, recovery) | The AM, PM, triage/dispatch, attention, and every route that hands off a stage |
| `delivery-git.md` | The git commit gate and commit norms: commit request, delivery commit flow, worklog timing, commit messages, the stage PR artifact, worker-lead state commits, the branch model, the merge queue | The PM, AM, `osp-pr`, `osp-build`, and every route that commits or merges |
| `review.md` | The review contract: review timing and depth, the Feature/Bug/Experiment review matrices, severity and response, reviewer gate artifacts | The reviewer, PM, routes, `osp-code-review`, `osp-receive-review` |
| `doc-system.md` | The document-system contract: type table, location, naming, front-matter, the per-type document tiers, living vs frozen, revision history, archive, docs index, one writer, and the ownership map | The document-type skills (`osp-prd`, `osp-trd`, `osp-sad`, `osp-adr`, `osp-spec`), `osp-doc-review`, `osp-propagate`, design skills, and the roles |
| `osp-worklog.md` | Worklog schema v2, three-way write discipline, consumers, never-rewrite rule | `scripts/osp_events.py`, role packages, `osp-status` |
| `teaching.md` | Style rules for client-facing text, the re-pitch protocol, checkpoint explanations | `osp-why`, `osp-architecture`, `osp-algorithm` |
| `roundtable.md` | Roundtable trigger contract (when to propose a room), evidence discipline, write-back rules | `osp-party-mode`, feature/bug routes |

## Ownership map (one owner per duplicated rule)

When a rule appears here and in another skill, the owner is the source of
truth; the other copy is a summary or pointer. Owners not in this directory:

| Rule | Owner |
|---|---|
| Document container rules (type list, location, naming, front-matter, living vs frozen) | `skills/osp-workflow/doc-system.md` |
| Capability routing detail (inventory, `--find`, fields) | `skills/osp-triage/SKILL.md` step 6 |
| Five-signal size rubrics and re-grade boundaries | `skills/osp-triage/triage.md` |
| Stage-PR form, L0/L1, body fields, branch rules, first-pass checklist | `skills/osp-pr/SKILL.md` |
| Merge gate and queue: ordering, preconditions, commands, refusals | `skills/osp-pr/references/osp-merge.md` |
| Review lenses, depths (quick/thorough/refactor) | `skills/osp-code-review/SKILL.md` |
| Review-response protocol | `skills/osp-receive-review/SKILL.md` |
| Worklog schema v2, write discipline, consumers | `skills/osp-workflow/osp-worklog.md` |
| Roundtable room mechanics and casting | `skills/osp-party-mode/SKILL.md` |
| Bug child rules (diagnostic/scope-change/duplicate) and P0 containment | `skills/osp-bug/references/osp-bug.md` |
| Bug framing method | `skills/osp-bug-framing/SKILL.md` |
| Architecture spine method | `skills/osp-architecture-design/SKILL.md` |
| Refactor discovery and execution | `skills/osp-refactor/SKILL.md` |
| Experiment checks, freeze detail, verdict enums, and Experiment child handoffs | `skills/osp-experiment/references/osp-experiment.md` + `routes/experiment-validation.md` |
| Refactor method | `skills/osp-refactor/SKILL.md` |
| T-large lane gates and execution | `skills/osp-feature/routes/feature-refactor.md`, `skills/osp-bug/routes/bug-refactor.md`, `osp-build` (implement-spec mode), `osp-integrated-acceptance` |
| Router/worker-lead duty detail and the worklog two-commit checklist | `roles/am/SKILL.md`, `roles/pm/SKILL.md` |

Rules with no owner outside this directory: the shared stage pipeline, merge
and accept, writeback and close, and the done gate (`protocol.md`); the Orca
adapter, placement self-check, stage handoff, handoff budget, lead-role
assignment, worker order, presentation assignment, triggers/threads/channels,
and size-history switching (`dispatch.md`); the commit request, delivery commit
flow, commit messages, stage PR rule, state commits, branch model, and merge
queue (`delivery-git.md`); review timing, the per-type review matrices, and
severity and response (`review.md`); the document tiers (`doc-system.md`).
