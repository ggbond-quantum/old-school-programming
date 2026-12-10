---
id: adr-2026-12-02-feature-route-structure
type: adr
work_item: K42
status: accepted
supersedes: null
owner: architect
created: 2026-12-02
---

# ADR: Feature route structure — one AM entry, two lanes, shared gates

- Date: 2026-12-02
- Status: accepted

## Context

Phase 2 delivered the generic Account Manager playbook (`skills/osp-workflow/SKILL.md`) and the `osp-triage` / `osp-attention` skills. That playbook defines one linear sequence for all five work types; it has no type-specific route, stage table, or document policy. The installed plugin still ships the pre-Phase-2 server version, so a packaged user can still be asked to start a role server.

The client works on one Feature work item at a time. A Feature can be small (a tiny change), medium (a normal feature), or large (a change that reshapes module boundaries, data flow, or public contracts). The top-level TRD already defines the five types, the two-gate model, the file truth hierarchy, and the three-layer roles. What is missing is the Feature-specific route: which stages run, which artifacts are produced, when the client is consulted, when a review is required, and how a large change is decomposed.

Two concurrent constraints shape this decision. First, product and technical design documents are **project-level living documents**, not per-feature copies; their writing format belongs to a separate document skill. Second, architecture design and debugging are separate skills, not part of `osp-workflow`. This route only sequences them and enforces their gates.

Role definitions now live in `roles/<id>/`; worklogs live in `.osp/roles/<id>/worklog.jsonl`. The `osp-triage` skill owns the generic type/family/attention classification; the Feature route must not fork it.

## Decision

1. **One entry, flat route files.** `osp-workflow` remains the only AM entry. Type-specific lanes live in flat files under `skills/osp-workflow/routes/`: `feature-agile.md` (T-small / T-medium) and `feature-architecture.md` (T-large). Shared contracts live in `protocol.md`; the Feature size rubric lives in `triage.md` and supplements — does not replace — `osp-triage`. No nested route directories.

2. **T-small.** The requirement analyst writes a small Spec in `docs/specs/` using the canonical template; `.osp/plan.md` mirrors its `- [ ]` criteria. The engineer runs TDD; review is optional; framing, merge, and acceptance may share one client checkpoint. PM and architect are skipped unless the work touches product scope or architecture, in which case the AM re-grades it.

3. **T-medium.** The PM updates the project-level living PRD; the requirement analyst writes the Spec; one mandatory framing pause follows, before architecture. The architect updates the living TRD after a targeted scan of the affected modules. The engineer runs TDD. Review is required when the code crosses more than one module or changes a public interface; otherwise the AM decides. Merge and acceptance share one client checkpoint.

4. **T-large.** The PM and requirement analyst first produce the product definition and a parent Spec. After framing, a **mandatory full-repository scan** runs before any architecture design: repository tree, module boundaries, imports/coupling, data pipelines, schemas, entry points, tests, and existing ADRs/TRDs. It uses TopoCodology when available and a deterministic agent scan otherwise; every architectural assertion carries `file:line` evidence. The architect then produces ADR(s) and updates the living TRD, the reviewer checks them, and the client decides the one-way doors. The parent is decomposed into child Feature Ks (T-small / T-medium only), each delivered through the agile lane. Propagation updates the TRD, ADR, docs index, and module map; the parent closes only after integrated acceptance.

5. **Parent and child.** The kanban gains a `parent` column. One parent has one branch; children commit sequentially on that branch; the parent merges once at close. Child Specs carry `parent: K<n>` in front-matter.

6. **Risk-based review.** T-small review is optional. T-medium review is mandatory when the code crosses more than one module or changes a public interface. Every T-large child delivery and every ADR/TRD is reviewed. The client may request a review at any time. When review is skipped, the AM signs the evidence gate only for reversible changes; one-way doors never skip. This amends the Feature row of the TRD acceptance matrix and the Phase 2 playbook's "the AM signs neither gate" for this route only.

7. **Commit and worklog.** Every stage produces an artifact commit and a worklog commit, each through the commit request gate. In a bot-group transport the producing role commits after AM approval; in L0 sub-agent transport the AM executes the commit, while the request and worklog attribution stay with the producing role. AM-owned kanban and child-index commits use `role: am` and AM self-approval; they contain no source or document content.

8. **Document tiers for Feature.** T-small: a small Spec. T-medium: living PRD + living TRD + Spec. T-large: living PRD + living TRD + ADR(s) + parent/child Specs. The document formats and authoring procedures belong to a separate document skill; `osp-workflow` only names artifacts and minimum contracts.

9. **Handoff.** The AM's `@` message plus the primary-document path, the stage checklist, and the next role's task brief is the handoff. No separate handoff file; the documents and worklog are the truth.

## Alternatives considered

- **Nested `routes/feature/agile.md`** — rejected: more directory depth without more clarity; the client asked for flat route files.
- **A top-level skill per lane** — rejected: multiple entries dilute the AM as the single account entry.
- **Keep the monolithic playbook** — rejected: type-specific stages and gates become conditional prose and cannot evolve independently.
- **Per-feature PRD/TRD directories** — rejected: project-level living documents are the source of truth; copies drift.
- **Mandatory review for every change** — rejected: attention cost; risk-based review keeps one-way doors covered.
- **Per-child branches and merges** — rejected: N merge gates for one requirement; the client handles one Feature item at a time.
- **Scan only inside the architecture skill** — rejected: the route must enforce the scan before design, independently of the skill's internals.
- **Use `.osp/plan.md` as the T-small Feature Spec** — rejected: the client wants a durable, reviewable Spec; the plan file remains the session mirror.

## Consequences

- Positive: each Feature tier gets the right ceremony; the full-repo scan is a hard precondition for large architecture work; parent/child traceability is explicit; the Feature route can evolve without touching Bug, Experiment, Architecture, or Algorithm routes.

- Negative / costs: more skill files; the AM must judge review and sign reversible evidence; Feature T-small now creates a durable Spec; a parent branch stays open until the parent closes.

- Follow-ups: update TRD 01/02/05 for the Feature T-small primary document, the Feature review row, and the kanban `parent` column; update `docs/README.md`; add `parent` to `scripts/osp_board.py` and its tests; rewrite `skills/osp-workflow/SKILL.md`; add `protocol.md`, `triage.md`, and the two route files; rebuild the plugin and remove the stale server/roleloader payload; implementation is tracked by the Feature Spec.

## Refs

- Phase 2 Spec: [2026-12-02-workflow-phase-2-am-attention.md](../specs/2026-12-02-workflow-phase-2-am-attention.md)

## Amendment 2026-12-10 — T-small framing

T-small no longer skips PM. The architect may be skipped; PM runs the compressed
path with at least one grill round and a closed census before the small Spec.
See [Spec K97](../specs/2026-12-10-grill-minimum.md).
- AM ADR: [2026-12-02-am-account-manager.md](2026-12-02-am-account-manager.md)
- TRD lifecycle and gates: [02-lifecycle-and-gates.md](../sad/06_runtime_view.md)
- TRD state layout: [05-state-layout-and-file-contracts.md](../sad/views/data-and-state.md)
