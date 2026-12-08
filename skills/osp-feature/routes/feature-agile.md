# Feature Agile Lane — T-small and T-medium

This route is loaded by `osp-workflow` after triage. It defines the stages, the
stage owner, the artifact, the gate, and the human touch. Shared gates live in
`../../osp-workflow/protocol.md`; the size rubric lives in `../../osp-triage/triage.md`.

## T-small

| # | Stage | Owner | Artifact | Gate | Human |
|---|---|---|---|---|---|
| 1 | intake | AM | Work item `K<n>`, size T-small, route agile | intake | No |
| 2 | problem definition | r-analyst | `osp-problem-definition` compressed mode: Socratic + up to 3 grill rounds; then `docs/specs/<date>-<slug>.md` | framing + commit | Up to 3 rounds (<=4 questions each) |
| 3 | implement | engineer | `osp-build` (one-shot allowed) + `osp-tdd`; one commit request per commit | commit | No |
| 4 | review | reviewer (optional) | `## Review` section in the Spec + worklog | review | No |
| 5 | merge + accept | AM + client | One combined merge+accept ticket | merge+accept | Yes, once |
| 6 | writeback + close | AM / reviewer | Docs index, worklog, Spec criteria checked, board `done` | done | No |

Rules:

- PM and architect are skipped. If the work touches product scope or
  architecture, the AM re-grades it to T-medium at the next boundary.
- The r-analyst runs `osp-problem-definition` in compressed mode. It presents
  each grill card itself in `direct`; in `relay` the AM presents the r-analyst's
  round verbatim. The grill is the framing gate, so there is no separate framing
  ticket.
- Review is optional; the AM decides, and the client may request one. When
  skipped, the AM signs the evidence gate only for reversible changes.
- The Spec is durable; `.osp/plan.md` mirrors its `- [ ]` criteria, and the Stop
  hook keeps reading `plan.md`.
- The done gate reads the Spec, not `plan.md`.

## T-medium

| # | Stage | Owner | Artifact | Gate | Human |
|---|---|---|---|---|---|
| 1 | intake | AM | Work item `K<n>`, size T-medium, route agile | intake | No |
| 2 | problem definition | PM + r-analyst | `osp-problem-definition`: PM Socratic + conditional brainstorming/deep-recon; r-analyst grill up to 5 rounds; PM writes the living PRD, r-analyst writes the Spec | commit + framing tickets | Up to 5 rounds (<=4 questions each) |
| 3 | architecture design | architect + ux-designer | `osp-ux` if user-visible; `osp-domain-modeling`; `osp-codebase-design`; `osp-architecture-design`; merge SAD/change-TRD deltas | commit + review | One-way doors only |
| 4 | implement | engineer | `osp-build` (full plan if over the threshold) + `osp-tdd`; one commit request per commit | commit | No |
| 5 | review | reviewer (conditional) | `## Review` section + worklog | review | No |
| 6 | merge + accept | AM + client | One combined merge+accept ticket | merge+accept | Yes, once |
| 7 | writeback + close | AM / reviewer | Docs index, worklog, board `done` | done | No |

Rules:

- The PM and architect update **living project documents**, not per-feature
  copies. The document-writing format belongs to the separate document skill.
- The grill inside `osp-problem-definition` is the framing gate; it sits before
  module design. The owning role presents each card in `direct`; in `relay` the
  AM presents it verbatim with requester attribution. A subagent without a
  channel or the host card returns the round instead of asking in chat. The
  client confirms the problem, boundaries, and acceptance through the rounds.
- **Roundtable proposal (framing)**: when the framing surfaces a real
  requirement or scope conflict — goals or stakeholders pulling in opposite
  directions that grill rounds cannot dissolve — the AM must propose a
  roundtable (`r-analyst`, `pm`, `b-analyst`; scenario 1 in
  `../../osp-workflow/roundtable.md`). The user decides whether to convene;
  it is never a gate and never a ticket.
- The architecture stage uses the living SAD plus a change TRD when needed: `osp-ux` (if user-visible),
  `osp-domain-modeling`, `osp-codebase-design`, and `osp-architecture-design`.
  Each produces a SAD/change-TRD delta; the architect merges them and is the only SAD/change-TRD
  writer. A targeted module scan replaces the full-repo scan at this tier.
- Review is mandatory when the code crosses more than one module or changes a
  public interface; otherwise the AM decides. The client may request one.
- Every stage follows the commit and worklog timing in `../../osp-workflow/protocol.md`.

## Child delivery (parent: K<n>)

A child Spec or plan carries `parent: K<n>`. Delivery runs `osp-build` or
`osp-implement-spec` in parent-branch mode: commits land on the parent branch
in sequence, the Feature project verification runs after the child, and no
per-child branch or merge is created. The parent returns to `review`.

## AM checklist (both tiers)

- [ ] Triage recorded type, size, lane, budget, links, and capabilities.
- [ ] `K<n>` row is `doing`; `.osp/plan.md` mirrors the Spec criteria.
- [ ] Every commit request has the exact files and non-empty evidence; no
      `--no-verify`; no out-of-scope files.
- [ ] T-small: PM/architect skipped or the item re-graded.
- [ ] T-small: at most 3 grill rounds; T-medium: at most 5 rounds; each round
      has at most 4 questions.
- [ ] Each grill card was presented by its owner in `direct`, or by the AM
      verbatim in `relay`; the ticket records `presented_by` / `proxy`.
- [ ] T-medium: grill answers are recorded in the shared note before the
      architecture stage.
- [ ] T-medium: UX/domain/codebase/architecture deltas are merged into the TRD;
      one writer; the NFR sweep and component map are present.
- [ ] Review decision follows `../../osp-workflow/protocol.md`; a skipped review records why and
      signs evidence only for reversible changes.
- [ ] One merge+accept ticket; the client approved both; the AM merged.
- [ ] Writeback, docs index, worklog, and the type-aware done gate passed.
- [ ] No server, database, console, or terminal CLI is started.

## Refs

- Entry: `../SKILL.md`
- Protocol: `../../osp-workflow/protocol.md`
- Roundtable triggers: `../../osp-workflow/roundtable.md`
- Size rubric: `../../osp-triage/triage.md`
- Attention tickets: `/osp-attention`
