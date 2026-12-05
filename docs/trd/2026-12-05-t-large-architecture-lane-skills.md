---
id: trd-2026-12-05-t-large-architecture-lane-skills
type: trd
work_item: K60
status: accepted
supersedes: null
owner: architect
created: 2026-12-05
---

# Change TRD — T-large architecture lane skills

- Date: 2026-12-05
- Work item: K60
- Related Spec: [2026-12-03-t-large-architecture-lane-skills.md](../specs/2026-12-03-t-large-architecture-lane-skills.md)
- Related ADR(s): [2026-12-03-t-large-architecture-lane-skills.md](../adr/2026-12-03-t-large-architecture-lane-skills.md)

## Context

The Feature and Bug T-large lanes already had stage tables, but seven stages
were route prose. This change implements the skill contracts that turn those
stages into reproducible evidence: scan and impact, baseline, document review,
Bug framing, decomposition, propagation, and integrated acceptance. It also
adds the parent-branch delivery mode to the existing build skills.

The document system is the SAD/ADR/change-TRD hierarchy. The lane writes per-K
scan artifacts, a change-level TRD, ADR(s) with the mandatory plain-language
summary, and SAD view deltas; propagation updates the SAD views and decision
log.

## SAD views touched

| SAD view | What changes | Why |
|---|---|---|
| `05_building_block_view` | Adds the Architecture lane skill group | The seven new skills are part of the skill portfolio. |
| `06_runtime_view` | Adds the T-large evidence chain and the parent-branch mode | The lane is now an implemented runtime path, not only route prose. |
| `09_architecture_decisions` | Amends the T-large lane log entry to the SAD/change-TRD wording | The decision source is the amended ADR; the SAD must agree. |

## Interfaces and data

- **Skills:** `osp-architecture-scan`, `osp-baseline`, `osp-doc-review`,
  `osp-bug-framing`, `osp-decompose`, `osp-propagate`,
  `osp-integrated-acceptance`; `osp-build` and `osp-implement-spec` gain the
  parent-branch mode.
- **Routes:** `feature-architecture.md`, `bug-architecture.md`,
  `feature-agile.md`, and `bug-agile.md` name the lane skills and the
  child-delivery note.
- **Protocol:** review, branch, propagation, and acceptance gates; the SAD is
  not a `primary_doc`.
- **Data/state:** `.osp/context/scans/K<n>-*.md`; the change-level TRD; SAD
  views/decision log; the derived docs index.
- **Compatibility:** no change to commit, merge, evidence, or done gates; no
  new user menu or runtime dependency.

## Constraints

- One parent branch, sequential child commits, one merge per parent.
- No server, database, console, terminal CLI, worktree, or PR dependency.
- Human touch budgets unchanged (Feature T-large 3-14, Bug T-large 3-4).
- The scan uses an independent read-only subagent when available and degrades
  to a read-only main agent.
- The SAD check runs only when the SAD version pair moves; this change stays at
  0.3.1.

## Alternatives considered

| Alternative | Why rejected |
|---|---|
| Keep the stages as route prose | Evidence gates would remain non-reproducible. |
| Extend `osp-code-review` for documents | Document review must check every durable document, not only a diff. |
| Extend `osp-create-epics-and-stories` | It is PRD/roadmap-driven and does not fit the parent-Spec/ADR inputs. |
| Per-child branches | Multiplies merge gates and violates the single-parent-branch rule. |

## Test strategy

- **RED evidence:** new tests for the seven skill contracts, route mappings,
  per-K scan paths, SAD/change-TRD references, and the parent-branch mode; no
  product code changes.
- **GREEN evidence:** `.venv/Scripts/python -m pytest -q` -> `189 passed`;
  `python scripts/osp_docs_index.py rebuild` / `check` -> `index: OK (127
  entries)`; `python scripts/osp_sad_check.py` -> `sad: OK (14 files, version
  0.3.1)`.
- **Regression scope:** workflow routes, skill package payload, docs index,
  SAD consistency, and the existing role/preflight tests.
- **Tabletop:** the Feature and Bug lanes were walked through with a synthetic
  parent in the Spec; it is a desk-check, not a real T-large pilot.

## Rollout and rollback

- **Rollout:** a normal merge to `master`; no version bump and no data
  migration.
- **Rollback:** revert the implementation commit; the new skills and route
  changes disappear together, and no persisted data is involved.
- **Monitoring:** the first real T-large use of either lane; record the touch
  count and any gate friction in the retrospective.

## Links

- SAD: [docs/sad/index.md](../sad/index.md)
- ADR: [2026-12-03-t-large-architecture-lane-skills.md](../adr/2026-12-03-t-large-architecture-lane-skills.md)
- Spec: [2026-12-03-t-large-architecture-lane-skills.md](../specs/2026-12-03-t-large-architecture-lane-skills.md)
- Evidence: `pytest -q` 189 passed; docs index and SAD checks green.
