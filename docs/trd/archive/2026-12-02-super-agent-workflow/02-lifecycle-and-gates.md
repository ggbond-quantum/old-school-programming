---
id: trd-super-agent-workflow-02-lifecycle-and-gates
type: trd
work_item: K37
status: draft
supersedes: null
owner: architect
created: 2026-12-02
---

# 02 Lifecycle and Stage Gates

> Up: [index.md](index.md) · Previous: [01 Object Model](01-object-model.md) · Next: [03 Attention Protocol](03-attention-protocol.md)

## Common Spine

All work items share one spine:

```
intake → framing → specify → dispatch → execute → review → accept → writeback → close
```

Types do not change the spine; they insert or replace stages.

## Five Lifecycles

| Type | Lifecycle | Type-specific gate |
|---|---|---|
| Feature | intake → framing → specify → dispatch → **RED** → implement → **GREEN** → review → accept → writeback → close | Spec readiness; merge gate |
| Bug | intake → framing → **RED (reproduce)** → fix → **GREEN (regression)** → review → accept → writeback → close | Reproduction evidence; no unrelated changes |
| Experiment | intake → framing → protocol → **instrument RED→GREEN** → run → measure → analyze → verdict → writeback → close | Pre-registration; reproducible results |
| Architecture | intake → framing → design (ADR/TRD) → decide → propagate → close | One-way-door decision; downstream consistency |
| Algorithm | intake → framing → protocol → experiments (child `K`) → analyze → verdict → propagate → close | Human-defined metric; protocol approved before running |

Architecture and Algorithm have no `execute/review` code segment; their "execution" is decision and propagation. Algorithm experiments are **child work items** linked to the parent via `blocked_by`, not stuffed into the parent's execution stage.

Bug rating is two-dimensional: **severity** (P0/P1/P2) drives urgency and interruption; **size** (T-small/T-medium/T-large) drives ceremony. Re-grade at intake, after framing, after the RED root cause (and after impact analysis for T-large), and at child decomposition; the Bug rubric lives in `osp-triage/triage.md`.

## Stages, Owners, Outputs

| Stage | Owner | Output | Gate | Human involvement |
|---|---|---|---|---|
| intake | AM | Work item (type/family/size/links/touch budget) | intake gate | No (P0 notification) |
| framing | r-analyst / architect / algo-designer | Confirmed framing record | framing gate | **Yes (mandatory)** |
| specify | Same | Primary document: Spec / ADR+TRD / Algorithm Note | readiness gate | One-way doors only |
| dispatch | AM | Tasks + self-contained briefs | readiness gate | No |
| execute | engineer | Branch + commits + evidence | commit gate | No |
| review | reviewer + AM | Review verdict + branch first-pass opinion | merge gate | **Yes (final merge)** |
| accept | Human | Acceptance record | acceptance gate | **Yes** |
| writeback | reviewer | Updated docs + docs index + worklog | writeback gate | No |
| close | AM | Kanban done + closing log | done gate | No |

## TDD Is the Execution Discipline for All Delivery/Evidence Types

| Type | RED | GREEN |
|---|---|---|
| Feature | The smallest failing test expressing the acceptance criterion | The same test passes; the full suite does not regress |
| Bug | A failing test that reproduces the defect | The same test passes; the regression test stays |
| Experiment | A failing test for the evaluation tool/data pipeline (**instrument correctness**) | The instrument test passes; the hypothesis is judged by the verdict, not by GREEN |

Three hard rules:

1. **RED must precede implementation**; the failure output goes into the commit's `evidence` field; no RED evidence, no review.
2. **Experiment TDD targets the instrument, not the hypothesis.** An experiment that rejects the hypothesis is still a successful experiment; only an untrustworthy instrument (irreproducible results, wrong metrics) is a failure. This goes into the Algorithm Note template.
3. **Do not write a second TDD spec**: every delivery task loads the existing `old-school-programming` skill; the workflow only requires it and checks its evidence.

## Three Gate Groups

### Definition gates (get the work right)

- **intake gate**: type, family, size, decision class, touch budget, links, required capabilities. Within AM authority; no human needed.
- **framing gate**: the human confirms the problem, boundaries, and acceptance criteria; one-way-door items also settle the decision question. This is the mandatory framing conversation; skipping it is a violation.
- **readiness gate**: acceptance criteria are checkable, `blocked_by` is closed or a provisional decision is recorded, capabilities are present, front-matter is valid.

### Execution gates (make the work safe)

- **commit gate**: the existing file-based request + Git hooks, per commit.
- **merge gate**: the AM does a first-pass review on the branch diff (scope, evidence, conflicts, local checks) and hands the opinion to the human; the human approves, then the AM merges. This is the second gate after the integration unit moves from commit to branch.

### Completion gates (prove the work)

- **acceptance gate**: reviewer evidence gate + human value gate, per the matrix below.
- **writeback gate**: documents updated, docs index appended, worklog recorded, no stale references.
- **done gate**: kanban `done` only after all of the above; the board skill must be type-aware.

## Acceptance Matrix

| Type | Agent-side evidence gate (reviewer) | Human acceptance gate | Done criterion |
|---|---|---|---|
| Feature | All Spec acceptance criteria green, tests pass, writeback complete; review is risk-based and mandatory for cross-module or public-interface changes; if skipped for a reversible change, the AM signs the evidence gate | Does the result solve the stated need? | Both gates pass |
| Bug | RED reproduction + GREEN regression + root cause + no unrelated changes (T-large: mainline baseline green) | Is the observed behavior fixed? (T-small may be batch-confirmed) | Both gates pass |
| Experiment | Instrument TDD evidence + pre-registration + reproducible result; a diagnostic finding is reviewer-signed | Does the verdict hold? (a validation Experiment; a diagnostic finding is confirmed at the parent's acceptance) | Both gates pass |
| Architecture | ADR written, invariants falsifiable, downstream Specs updated or marked unaffected | The decision itself (human chooses) | ADR accepted + downstream closed |
| Algorithm | Problem formalized, human-defined metric, baseline, candidates, protocol, reproducible results | Protocol approved + verdict (human chooses) | Protocol and verdict recorded |

The core is the **two-gate model**: the reviewer owns evidence, the human owns value; the AM may sign neither. Feature-route exception: when review is skipped for a reversible change, the AM signs the evidence gate; one-way doors and T-large never skip review (ADR [2026-12-02-feature-route-structure](../../../adr/2026-12-02-feature-route-structure.md)).

## Two Exceptions

1. **P0**: the AM may open `doing` and dispatch immediately; framing is deferred but must be recorded before close; review and acceptance are not skipped. A P0 containment revert or fix-forward may merge without RED for the revert; re-landing the fix requires RED → GREEN.
2. **T-small**: framing may be batched; merge and accept may be combined into one checkpoint. A Feature T-small uses a small durable Spec in `docs/specs/`; `.osp/plan.md` mirrors it. A Bug T-small may use `.osp/plan.md` as its primary document. An Experiment T-small may use a compressed protocol and batch framing with protocol, but it still commits the pre-registration before the run. Compress the ceremony, not the gates.

## Human Touch Budget

| Type | Framing | Decision | Merge | Acceptance | Total |
|---|---|---|---|---|---|
| Feature | 1–3 / 1–5 / 1–10 (by tier) | 0–2 | 1 | 1 | T-small 3–5; T-medium 3–9; T-large 3–14 |
| Bug (T-small/T-medium) | 1 (batchable) | 0 | 1 (batchable) | 1 (T-small batch) | 2–3 |
| Bug (T-large) | 1 | 1 | 1 (+ P0 containment) | 1 | 3–4 |
| Experiment | 1 | 1 (protocol) | 0 | 1 (verdict) | 3 |
| Architecture | 1 | 1 (decision is acceptance) | 0 | 0 | 2 |
| Algorithm | 1 | 1 (protocol) | 0 | 1 (verdict) | 3 |

Over budget triggers a retrospective, not silent overtime. This table is also the basis for the attention slot limit.

An Experiment's 3 touches apply to a standalone/own-verdict experiment; T-small
may batch framing and protocol into 2. A child Experiment is covered by the
parent's gates and adds 0 unless it changes the parent's metric, decision rule,
budget, or scope (then +1 protocol touch). A Bug diagnostic child is capped at
T-medium.

Feature framing is tiered: T-small 1–3, T-medium 1–5, T-large 1–10 round. The
caps are ceilings, not targets; the grill stops on the done checklist. One
framing round is one touch.

Experiment re-grades at intake, after protocol, after instrument GREEN, and at
child decomposition.

## Kanban State Machine

Coarse status lives in [kanban.md](../../../../.osp/kanban.md); the fine-grained stage lives in the primary document front-matter or `.osp/plan.md`:

```
backlog ──> doing ⇄ blocked
              │  ⇅
           parked
              │
            done
```

- Add `parked` for attention overflow parking; `blocked` must record a wake condition.
- `backlog → done` is not allowed.
- `doing` means any active stage; the exact stage is in the front-matter `stage`.
