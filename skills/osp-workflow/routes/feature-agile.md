# Feature Agile Lane — T-small and T-medium

This route is loaded by `osp-workflow` after triage. It defines the stages, the
stage owner, the artifact, the gate, and the human touch. Shared gates live in
`../protocol.md`; the size rubric lives in `../triage.md`.

## T-small

| # | Stage | Owner | Artifact | Gate | Human |
|---|---|---|---|---|---|
| 1 | intake | AM | Work item `K<n>`, size T-small, route agile | intake | No |
| 2 | specify | r-analyst | `docs/specs/<date>-<slug>.md` (canonical Spec, <=400 words) + front-matter | readiness | One batched clarification |
| 3 | implement | engineer | Code + tests, RED -> GREEN; one commit request per commit | commit | No |
| 4 | review | reviewer (optional) | `## Review` section in the Spec + worklog | review | No |
| 5 | merge + accept | AM + client | One combined merge+accept ticket; framing batched here | merge+accept | Yes, once |
| 6 | writeback + close | AM / reviewer | Docs index, worklog, Spec criteria checked, board `done` | done | No |

Rules:

- PM and architect are skipped. If the work touches product scope or
  architecture, the AM re-grades it to T-medium at the next boundary.
- Review is optional; the AM decides, and the client may request one. When
  skipped, the AM signs the evidence gate only for reversible changes.
- The Spec is durable; `.osp/plan.md` mirrors its `- [ ]` criteria, and the Stop
  hook keeps reading `plan.md`.
- The done gate reads the Spec, not `plan.md`.

## T-medium

| # | Stage | Owner | Artifact | Gate | Human |
|---|---|---|---|---|---|
| 1 | intake | AM | Work item `K<n>`, size T-medium, route agile | intake | No |
| 2 | product design | PM | Update the project-level living PRD `features.md` | commit | No |
| 3 | requirement analysis | r-analyst | `docs/specs/<date>-<slug>.md` Spec with checkable criteria | commit | No |
| 4 | framing | AM + client | Framing ticket: problem, boundaries, acceptance | framing | Yes, once |
| 5 | module design | architect | Update the living TRD `architecture.md` / `conventions.md`; targeted scan of affected modules | commit | No |
| 6 | implement | engineer | Code + tests, RED -> GREEN; one commit request per commit | commit | No |
| 7 | review | reviewer (conditional) | `## Review` section + worklog | review | No |
| 8 | merge + accept | AM + client | One combined merge+accept ticket | merge+accept | Yes, once |
| 9 | writeback + close | AM / reviewer | Docs index, worklog, board `done` | done | No |

Rules:

- The PM and architect update **living project documents**, not per-feature
  copies. The document-writing format belongs to the separate document skill.
- The framing gate is mandatory and sits after requirement analysis, before
  module design. The client confirms the problem, boundaries, and acceptance.
- The architect does a targeted scan of the affected modules; the full-repo scan
  belongs to the architecture lane.
- Review is mandatory when the code crosses more than one module or changes a
  public interface; otherwise the AM decides. The client may request one.
- Every stage follows the commit and worklog timing in `../protocol.md`.

## AM checklist (both tiers)

- [ ] Triage recorded type, size, lane, budget, links, and capabilities.
- [ ] `K<n>` row is `doing`; `.osp/plan.md` mirrors the Spec criteria.
- [ ] Every commit request has the exact files and non-empty evidence; no
      `--no-verify`; no out-of-scope files.
- [ ] T-small: PM/architect skipped or the item re-graded.
- [ ] T-medium: the framing answer is recorded before module design.
- [ ] Review decision follows `../protocol.md`; a skipped review records why and
      signs evidence only for reversible changes.
- [ ] One merge+accept ticket; the client approved both; the AM merged.
- [ ] Writeback, docs index, worklog, and the type-aware done gate passed.
- [ ] No server, database, console, or terminal CLI is started.

## Refs

- Entry: `../SKILL.md`
- Protocol: `../protocol.md`
- Size rubric: `../triage.md`
- Attention tickets: `/osp-attention`
