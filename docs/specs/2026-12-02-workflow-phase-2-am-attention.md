---
id: spec-2026-12-02-workflow-phase-2-am-attention
type: spec
work_item: K38
status: satisfied
supersedes: null
owner: r-analyst
created: 2026-12-02
---

# Spec: Workflow Phase 2 — AM and Attention Protocol (L0)

- Date: 2026-12-02
- Status: satisfied
- traces_to: TRD [03 Attention Protocol](../trd/2026-12-02-super-agent-workflow/03-attention-protocol.md), [04 Execution Protocol](../trd/2026-12-02-super-agent-workflow/04-execution-and-orca.md), [07 Rollout](../trd/2026-12-02-super-agent-workflow/07-metrics-rollout-and-out-of-scope.md)
- Tech refs: TRD 05 file contracts

## Background

Phase 1 made the file contracts real. Phase 2 adds the human-facing account manager and the attention protocol in **single-host L0**: the AM is the only account entry, triage routes work to specialists, and the inbox/slots/checkpoints govern human attention. Orca dispatch and the PR merge gate stay in Phase 3.

## Scope

**In scope**

- `am` and `algo-designer` role packages.
- Retire `dev` and `osp-architect` (`status = "inactive"`).
- `osp-triage` and `osp-attention` skills.
- `osp-workflow` rewritten as the AM playbook.
- Role package self-references updated to `.osp/roles/` (Bug pilot).
- `docs/README.md` reading guide.
- ADR for the AM and attention protocol (Architecture pilot).

**Out of scope**

- Orca worker dispatch, PR/merge gate, and event write-back (Phase 3).
- Algorithm Note template and the Experiment lifecycle (Phase 4).
- Hook, commit gate, or evidence gate behavior changes.

## Work breakdown

| # | Work | Concrete changes |
|---|---|---|
| 1 | AM role | `.osp/roles/am/role.toml` + `SKILL.md` + empty `worklog.jsonl`; single account entry, triage, scheduling, attention queue, PR first pass, merge |
| 2 | Algorithm role | `.osp/roles/algo-designer/role.toml` + `SKILL.md` + empty `worklog.jsonl`; metric, baseline, candidates, protocol, verdict |
| 3 | Retire roles | `dev` and `osp-architect`: `status = "inactive"` in `role.toml`; keep directories and worklogs |
| 4 | Triage skill | `skills/osp-triage/SKILL.md`: type/family/size/decision class/attention budget/links/capabilities; create the work item |
| 5 | Attention skill | `skills/osp-attention/SKILL.md`: ticket schema, mandatory vs consultation, slots, checkpoints, silence, interruption matrix |
| 6 | Workflow rewrite | `skills/osp-workflow/SKILL.md` becomes the AM playbook for the five types in L0 |
| 7 | Bug pilot | Role `SKILL.md` / `role.toml` self-references move from `roles/` to `.osp/roles/` |
| 8 | Architecture pilot | `docs/adr/2026-12-02-am-account-manager.md` accepted |
| 9 | Docs/tests | `docs/README.md` reading guide; `tests/test_osp_routing.py` expects 12 roles |

## Pilot

| Item | Type | Scope | Evidence |
|---|---|---|---|
| K38 | Feature | Phase 2 substrate | this Spec + green tests |
| K39 | Architecture | AM/attention ADR | accepted ADR |
| K40 | Bug | role self-references | zero old root `roles/` in `.osp/roles/` packages |

## Acceptance criteria

- [x] `am` and `algo-designer` packages exist with `role.toml`, `SKILL.md`, and `worklog.jsonl`; both pass the role preflight test.
- [x] `am/SKILL.md` defines the single account entry, triage, scheduling, attention queue, PR first pass, merge, and the prohibitions.
- [x] `dev` and `osp-architect` have `status = "inactive"` and keep their directories and worklogs.
- [x] `osp-triage` and `osp-attention` exist with valid skill frontmatter and the required sections (ticket schema, slots, checkpoints, silence).
- [x] `osp-workflow` is the AM playbook: intake → framing → specify → execute (TDD) → review → merge → accept → writeback; no server or terminal CLI.
- [x] Role package self-references use `.osp/roles/`; zero old root `roles/` references remain in `.osp/roles/**/*.md` and `role.toml`.
- [x] `docs/README.md` reading guide names the AM and the new roles.
- [x] `uv run pytest -q` is green.
- [x] ADR `docs/adr/2026-12-02-am-account-manager.md` is accepted and records the AM/attention protocol.
- [x] Pilot: K38, K39, and K40 are `done` with evidence; touches stay within budget; zero gate bypasses.
- [x] The state stays in OBSERVING; no hook or gate behavior changes.

## Evidence

- Roles: `.osp/roles/am/` and `.osp/roles/algo-designer/` have `role.toml`, `SKILL.md`, and `worklog.jsonl`; `dev` and `osp-architect` are `status = "inactive"`.
- Skills: `osp-triage` and `osp-attention` added; `osp-workflow` is the AM playbook.
- Role references: 11 role files updated; 0 old root `roles/` refs; 0 double prefixes.
- Docs: `docs/README.md` reading guide includes the AM, requirement analyst, architect, algorithm designer, and reviewer.
- Tests: `uv run pytest -q` -> 80 passed in 99.64s.
- ADR: `docs/adr/2026-12-02-am-account-manager.md` accepted.
- Pilot: K38 (feature), K39 (architecture), K40 (bug) are done; touches used 1/3, 1/2, 1/2 (the single `开始 Phase 2` instruction plus the earlier design approvals); zero gate bypasses.
- State: OBSERVING; no hook or gate behavior changes.

## Write-back check

- [x] New architectural decision made? → ADR `2026-12-02-am-account-manager.md`
- [x] Conventions or architecture changed? → update TRD 05 if a file contract changes
- [x] Project structure changed? → refresh the digest: `python scripts/osp_init.py`
