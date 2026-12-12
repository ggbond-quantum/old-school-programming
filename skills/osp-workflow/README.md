# OSP shared-contract directory (not a skill)

This directory is the shared-contract home for the six type workflows
(`osp-feature`, `osp-bug`, `osp-experiment`, `osp-architecture`,
`osp-algorithm`, `osp-mvp`). It is **not a registered
skill and has no user trigger**; the workflow skills and routes load these
files by path ([ADR 2026-12-11](../../docs/adr/2026-12-11-demote-osp-workflow-to-contract-directory.md)).

`osp-attention` and `osp-watchdog` are registered skills (K107); their complete
contracts live in `skills/osp-attention/references/` and
`skills/osp-watchdog/references/`. This directory owns the shared protocol
documents and the two remaining internal contracts, `osp-worklog.md` and
`osp-extension.md`.

## Files

| File | Owns | Read by |
|---|---|---|
| `protocol.md` | The shared stage pipeline, the document tiers, the per-type review matrices, severity, commit request/flow, commit messages, branch model, merge queue, lane gates, child handoffs, placement self-check, stage handoff, lead roles, presentation, triggers/threads/channels, done gate, decision routes | The six workflow SKILL.md files and every `routes/*.md` |
| `teaching.md` | Style rules for client-facing text, the re-pitch protocol, checkpoint explanations | `osp-why`, `osp-architecture`, `osp-algorithm`, decision routes |
| `roundtable.md` | Roundtable trigger contract (when to propose a room), evidence discipline, write-back rules | `osp-party-mode`, `osp-architecture`, `osp-algorithm`, feature/bug routes |
| `orca-adapter.md` | The only multi-agent adapter: placement, handoffs, events/triggers, presentation, prohibitions | The AM, PM, triage/dispatch, attention, and every route that hands off a stage |
| `doc-system.md` | The document-system contract: type table, location, naming, front-matter, living vs frozen, revision history, archive, docs index, one writer, and the ownership map | The document-type skills (`osp-prd`, `osp-trd`, `osp-sad`, `osp-adr`, `osp-spec`), `osp-doc-review`, `osp-propagate`, design skills, and the roles |
| `osp-worklog.md` | Worklog schema v2, three-way write discipline, consumers, never-rewrite rule | `scripts/osp_events.py`, role packages, `osp-status` |
| `osp-extension.md` | Extension registry schema, activation, stage application, validation | `scripts/osp_extension.py`, architecture/algorithm routes |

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
| Extension registry schema and stage application | `skills/osp-workflow/osp-extension.md` |
| Worklog schema v2, write discipline, consumers | `skills/osp-workflow/osp-worklog.md` |
| Roundtable room mechanics and casting | `skills/osp-party-mode/SKILL.md` |
| Bug child rules (diagnostic/scope-change/duplicate) | `skills/osp-bug/references/osp-bug.md` |
| Bug framing method | `skills/osp-bug-framing/SKILL.md` |
| Architecture spine method | `skills/osp-architecture-design/SKILL.md` |
| Architecture scan method | `skills/osp-architecture-scan/SKILL.md` |
| Experiment freeze detail and verdict enums | `skills/osp-experiment/SKILL.md` + `routes/experiment-validation.md` |
| Refactor method | `skills/osp-refactor/SKILL.md` |
| T-large lane execution | `skills/osp-feature/routes/feature-refactor.md`, `skills/osp-bug/routes/bug-refactor.md`, `osp-build` (implement-spec mode), `osp-integrated-acceptance` |

Rules with no owner outside this directory (protocol.md is canonical): the
document tiers, the per-type review matrices, severity and response, the
commit request and delivery commit flow, commit messages, the branch model,
the lead-role table, presentation, the triggers/threads/channels
contract, the placement self-check, the stage handoff, the handoff budget,
the done gate, and P0 containment.
