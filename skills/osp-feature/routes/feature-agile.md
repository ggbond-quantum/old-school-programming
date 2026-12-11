# Feature Agile Lane — T-small and T-medium

This route is loaded by `osp-workflow` after triage. It defines the stages, the
stage owner, the artifact, the gate, and the human touch. Shared gates live in
`../../osp-workflow/protocol.md`; the size rubric lives in `../../osp-triage/triage.md`.

## T-small

| # | Stage | Owner | Artifact | Gate | Human |
|---|---|---|---|---|---|
| 1 | intake | router | Work item `K<n>`, size T-small, route agile | intake | No |
| 2 | problem definition | pm (worker lead) | `osp-problem-definition` compressed mode: Socratic + at least one grill round (up to 3); then `docs/specs/<date>-<slug>.md`; requirement commit | framing + requirement commit | 1–3 rounds (<=4 questions each) |
| 3 | implement | engineer | `osp-build` (one-shot allowed) + `osp-tdd`; files and evidence reported to the PM | review baseline | No |
| 4 | review | reviewer | `## Review` section in the Spec + worklog; reviews the worktree before commit | review | No |
| 5 | commit + merge + accept | pm commit batch; router + client merge | Post-review batch; one combined merge+accept ticket | commit + merge+accept | Yes, once |
| 6 | writeback + close | worker lead / reviewer; router closes | Docs index, worklog, Spec criteria checked, board `done` | done | No |

Rules:

- The architect is skipped; PM runs the compressed framing path. If the work
  touches product scope or architecture, the worker lead re-grades it to
  T-medium at the next boundary.
- pm runs `osp-problem-definition` in compressed mode: at least one grill round
  (1–2 questions), repeat until the eight-category census closes. It presents
  each card itself in both modes as the worker lead. The grill is the framing
  gate, so there is no separate framing ticket.
- Review is optional; the worker lead decides, and the client may request one.
  When skipped, the route lead (the router in `direct`, the PM in `relay`) signs
  the evidence gate only for reversible changes.
- The Spec is durable; `.osp/plan.md` mirrors its `- [ ]` criteria, and the Stop
  hook keeps reading `plan.md`.
- The done gate reads the Spec, not `plan.md`.

## T-medium

| # | Stage | Owner | Artifact | Gate | Human |
|---|---|---|---|---|---|
| 1 | intake | router | Work item `K<n>`, size T-medium, route agile | intake | No |
| 2 | problem definition | pm (worker lead) | `osp-problem-definition`: PM Socratic + conditional brainstorming/deep-recon; grill at least one round (up to 5); PM writes the living PRD and the Spec (framing baseline); requirement commit | requirement commit + framing tickets | 1–5 rounds (<=4 questions each) |
| 3 | architecture design deltas | ux-designer, then architect (PM-dispatched) | Ordered: `osp-ux` if user-visible -> `osp-domain-modeling` -> `osp-codebase-design` -> `osp-architecture-design`; the architect merges SAD/change-TRD deltas. No PRD/Spec edits here; downstream consequences go to the change TRD `## Downstream deltas`. | design deltas recorded | One-way doors only |
| 4 | document convergence | PM + ux-designer; architect finalizes | One pass per document: PM syncs the Spec once; PM and UX sync the PRD once on disjoint files; architect finalizes the change TRD/SAD. One review covers all. | convergence | No |
| 5 | implement | engineer (PM-dispatched) | `osp-build` (full plan if over the threshold) + `osp-tdd`; files and evidence reported to the PM | review baseline | No |
| 6 | review | reviewer (conditional) | `## Review` section + worklog; reviews the worktree before commit | review | No |
| 7 | commit + merge + accept | pm commit batch; router + client merge | Post-review batch; one combined merge+accept ticket | commit + merge+accept | Yes, once |
| 8 | writeback + close | worker lead / reviewer; router closes | Docs index, worklog, board `done` | done | No |

Rules:

- The PM and architect update **living project documents**, not per-feature
  copies, and only at the document convergence stage. The document-writing
  format belongs to the separate document skill.
- The grill inside `osp-problem-definition` is the framing gate; it sits before
  module design. At least one round; repeat until the eight-category census
  closes. The owning role presents each card in `direct`; in `relay` PM
  presents its own round and relays a subagent's round verbatim
  (`proxy: true`). A subagent without a channel or the host card returns the
  round instead of asking in chat. The client confirms the problem, boundaries,
  and acceptance through the rounds.
- **Roundtable proposal (framing)**: when the framing surfaces a real
  requirement or scope conflict — goals or stakeholders pulling in opposite
  directions that grill rounds cannot dissolve — the worker lead must propose a
  roundtable (`pm`, `b-analyst`; scenario 1 in
  `../../osp-workflow/roundtable.md`). The user decides whether to convene;
  it is never a gate and never a ticket.
- The architecture stage uses the living SAD plus a change TRD when needed: `osp-ux` (if user-visible),
  `osp-domain-modeling`, `osp-codebase-design`, and `osp-architecture-design`.
  Each produces a SAD/change-TRD delta; the architect merges them (the
  sole-writer rule is owned by `osp-architecture-design`). A targeted module scan replaces the full-repo scan at this tier.
- **Framing baseline.** The stage-2 Spec and PRD are a framing baseline, not a
  freeze. Architecture design deltas are recorded in the change TRD's
  `## Downstream deltas` section; neither document is edited between design
  sub-steps.
- **Ordered design deltas.** Stage 3 runs UX -> domain -> codebase ->
  architecture. The same owner runs its consecutive skills in one dispatch; the
  architect merges the SAD/change-TRD deltas.
- **One convergence pass.** Stage 4 is the only post-design PRD/Spec sync
  before implementation: one Spec pass, one PRD pass on disjoint files, one
  TRD/SAD finalization, and one review. A second pass requires a named new
  decision or a client ticket.
- **Handoff budget.** The worker lead dispatches a role at most twice per stage:
  one initial dispatch and one batched revision. All review findings go into that
  revision brief; a third dispatch requires a named new decision or a client
  ticket. A consequence already settled by a confirmed rule is applied by the
  document owner with its source recorded, not re-asked across roles.
- Review is mandatory when the code crosses more than one module or changes a
  public interface; otherwise the worker lead decides. The client may request one.
- Every stage follows the delivery commit flow and worklog timing in
  `../../osp-workflow/protocol.md`: the requirement artifact is committed first,
  the worktree is reviewed, then the PM commits the post-review batch.

## Child delivery (parent: K<n>)

A child Spec or plan carries `parent: K<n>`. Delivery runs `osp-build` or
`osp-implement-spec` in parent-branch mode: commits land on the parent branch
in sequence, the Feature project verification runs after the child, and no
per-child branch or merge is created. The parent returns to `review`.

## Route checklist (both tiers)

- [ ] Triage recorded type, size, lane, budget, links, and capabilities.
- [ ] `K<n>` row is `doing`; `.osp/plan.md` mirrors the Spec criteria.
- [ ] The requirement commit exists before design; every batch commit request
      names the producing role, lists the exact files, and carries non-empty
      evidence; no `--no-verify`; no out-of-scope files.
- [ ] T-small: the architect skipped; PM ran the compressed framing and the item was re-graded if it touched product scope or architecture.
- [ ] T-small: at least 1, at most 3 rounds; T-medium: at least 1, at most 5; each round has at most 4 questions.
- [ ] At least one round recorded (or a parent framing inherited with `D<n>`); the eight-category census is closed; the client confirmed the problem statement.
- [ ] Each grill card was presented by the PM worker lead (delivery single
      client interface); `presented_by` / `proxy` recorded.
- [ ] T-medium: grill answers are recorded in the shared note before the
      architecture stage.
- [ ] T-medium: the stage-2 Spec/PRD are marked as the framing baseline; no
      PRD/Spec edit happened between stage-3 design sub-steps.
- [ ] T-medium: UX/domain/codebase/architecture deltas are merged into the TRD;
      one writer; the NFR sweep and component map are present.
- [ ] T-medium: stage 4 is one convergence pass per document; the worker lead did
      not dispatch a role per finding or per document consequence.
- [ ] T-medium: no role received a third dispatch in one stage without a named
      new decision or a client ticket.
- [ ] Review decision follows `../../osp-workflow/protocol.md`; a skipped review records why and
      signs evidence only for reversible changes.
- [ ] One merge+accept ticket; the client approved both; the router merged (PM
      in relay).
- [ ] Writeback, docs index, worklog, and the type-aware done gate passed.
- [ ] No server, database, console, or terminal CLI is started.

## Refs

- Entry: `../SKILL.md`
- Protocol: `../../osp-workflow/protocol.md`
- Roundtable triggers: `../../osp-workflow/roundtable.md`
- Size rubric: `../../osp-triage/triage.md`
- Attention tickets: `/osp-attention`
