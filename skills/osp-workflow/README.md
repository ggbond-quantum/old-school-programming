# OSP shared-contract directory (not a skill)

This directory is the shared-contract home for the four type workflows
(`osp-feature`, `osp-bug`, `osp-experiment`, `osp-mvp`). It is **not a registered
skill and has no user trigger**; the workflow skills and routes load these
files by path ([ADR 2026-12-11](../../docs/adr/2026-12-11-demote-osp-workflow-to-contract-directory.md)).
One contract theme per file
([ADR 2026-12-16](../../docs/adr/2026-12-16-osp-workflow-theme-reorganization.md)).

`osp-attention` and `osp-watchdog` are registered skills (K107); their complete
contracts live in their own `SKILL.md`. This directory owns the shared protocol
documents and the internal contract, `worklog.md`.

## Files

| File | Owns | Read by |
|---|---|---|
| `README.md` | This index and the ownership map | Anyone navigating the directory |
| `protocol.md` | Shared stage pipeline, merge/accept, writeback/close, done gate and parent | The four workflow SKILL.md files and every `routes/*.md` |
| `dispatch.md` | Orca adapter, placement, stage handoff and budget, lead roles, worker order, presentation, triggers/threads/channels, size-history switching, dispatch mechanics | The AM, PM, triage/dispatch, attention, and every route that hands off a stage |
| `delivery-git.md` | Commit request and flow, commit messages, stage PR, state commits, branch model, merge queue | The PM, AM, `osp-pr`, `osp-build`, and every route that commits or merges |
| `review.md` | Review timing, the Feature/Bug/Experiment matrices, severity and response | The reviewer, PM, routes, `osp-code-review`, `osp-receive-review` |
| `doc-system.md` | Type table, tiers, living vs frozen, front-matter, naming, archive, docs index, one writer | The document-type skills, `osp-doc-review`, `osp-propagate`, design skills, and the roles |
| `worklog.md` | Worklog schema v2, script-only writers, consumers, two-commit checklist | `scripts/osp_events.py`, role packages, `osp-status` |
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
| Stage-PR form, body fields, branch rules, first-pass checklist | `skills/osp-pr/SKILL.md` |
| Merge gate and queue: ordering, preconditions, commands, refusals | `skills/osp-pr/references/merge.md` |
| Review lenses, depths (quick/thorough/refactor) | `skills/osp-code-review/SKILL.md` |
| Review-response protocol | `skills/osp-receive-review/SKILL.md` |
| Worklog schema v2, write discipline, consumers | `skills/osp-workflow/worklog.md` |
| Roundtable room mechanics and casting | `skills/osp-party-mode/SKILL.md` |
| Bug child rules (diagnostic/scope-change/duplicate) and P0 containment | `skills/osp-bug/SKILL.md` |
| Bug framing method | `skills/osp-bug-framing/SKILL.md` |
| Architecture spine method | `skills/osp-architecture-design/SKILL.md` |
| Refactor discovery, method, and execution | `skills/osp-refactor/SKILL.md` |
| Experiment checks, freeze detail, verdict enums, and Experiment child handoffs | `skills/osp-experiment/SKILL.md` + `routes/experiment-validation.md` |
| T-large lane gates and execution | `skills/osp-feature/routes/feature-refactor.md`, `skills/osp-bug/routes/bug-refactor.md`, `osp-build` (implement-spec mode), `osp-integrated-acceptance` |

Rules with no owner outside this directory live in the file named by the table
above (one theme per file). Role packages are persona-only
(`roles/<id>/SOUL.md`); all operating procedures live in `skills/osp-*/SKILL.md`.
