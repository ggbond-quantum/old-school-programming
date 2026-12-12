# Feature Architecture Lane — T-large

This route is loaded by `osp-feature` after triage. It handles a Feature that
changes module boundaries, data flow, or public contracts. The architecture
design procedure belongs to the architecture skills; this route defines the
sequence, the artifacts, the gates, and the human decisions.

## Stage table

| # | Stage | Owner | Artifact | Gate | Human |
|---|---|---|---|---|---|
| 1 | intake | router | Parent work item `K<n>`, size T-large, route architecture | intake | No |
| 2 | problem definition | pm (worker lead) | `osp-problem-definition`: brainstorming (six dimensions) + grill (up to 10 rounds, ≤4 questions each) + repeat; parent Spec + PRD; TRD started when a major route change appears; requirement commit | requirement commit + framing tickets | 1–10 rounds |
| 3 | full-repo scan | architect | `osp-architecture-scan` mode `full`: `.osp/context/scans/K<n>-architecture-scan.md` + receipt | scan | No |
| 4 | UX contract | pm | `osp-prd`: phase behavior and flows; SAD/change-TRD delta proposals | delta | No |
| 5 | domain model | architect | `osp-domain-modeling`: `docs/CONTEXT.md` + SAD/change-TRD delta | delta | No |
| 6 | codebase design | architect | `osp-codebase-design`: change-TRD module/seam delta + SAD view proposal | delta | No |
| 7 | architecture design | architect | `osp-architecture-design`: ADR(s) with plain-language summary + SAD view deltas; finalizes the TRD opened at framing when a major route change appears | delta | No |
| 8 | prototype (conditional) | engineer / architect | `osp-prototype`: throwaway branch + validated decision in the change TRD/ADR | decision captured | No |
| 9 | design review | reviewer | `osp-doc-review`: `## Document review` (SAD/ADR/change TRD consistency) | design review | No |
| 10 | decision | client | One-way-door ticket; ADR accepted; plain-language summary referenced | decision | Yes |
| 11 | decomposition | worker lead + architect | `osp-decompose`: child Feature Ks + child Spec skeletons + parent child index + board `parent` | decomposition | No |
| 12 | child delivery | each child's roles (PM-dispatched) | Child runs `feature-agile.md` with `osp-build` / `osp-implement-spec` parent-branch mode (T-small / T-medium only) | per child | Child acceptance, batchable |
| 13 | propagation | architect | `osp-propagate`: change TRD / SAD views + decision log / ADR links / docs index / module map updated | propagation | No |
| 14 | post-propagation review | reviewer | `osp-doc-review`: second `## Document review` verdict | design review | No |
| 15 | integrated acceptance | router + client | `osp-integrated-acceptance` + `osp-merge`: evidence table, SAD/change-TRD check, one merge+accept ticket | integrated acceptance + merge | Yes |
| 16 | writeback + close | worker lead / reviewer; router closes | Parent done gate | done | No |

The PM worker lead presents every delivery framing grill card; at least one
round, repeat until the eight-category census closes; a prepared specialist
round is presented verbatim (`proxy: true`). A subagent without a channel or
the host card returns the round instead of asking in chat. The requirement
artifact is committed at stage 2; the architecture
documents stay uncommitted in the item worktree and join the delivery
post-review batch after the final code review, before merge. The client
decision reads the ADR from the worktree.

## Full-repo scan gate

The scan is mandatory and runs **after problem definition, before architecture
design**.

- **Skill**: `osp-architecture-scan` mode `full`.
- **Scope**: repository tree, module boundaries, imports/coupling, data
  pipelines (entry -> transform -> store/output), schemas/config, entry points,
  tests, existing SAD views, the decision log, ADRs, and change TRDs.
- **Executor**: an independent read-only subagent; when no subagent exists, the
  main agent runs read-only and records `no subagent capability`.
- **Output**: `.osp/context/scans/K<n>-architecture-scan.md`, with `file:line`
  evidence for every architectural assertion and a `## Receipt`.
- **Gate**: the artifact exists, the receipt matches HEAD, skipped items are
  recorded, and no load-bearing assertion is unknown. No scan, no architecture
  design. The worker lead checks the receipt; the architect owns the content.

## Architecture design and decision

- `osp-prd` writes the phase behavior (when user-visible);
  `osp-domain-modeling` produces `docs/CONTEXT.md` and the glossary delta;
  `osp-codebase-design` produces the module/seam delta;
  `osp-architecture-design` is the sole SAD writer and produces the ADR(s) with
  the mandatory plain-language summary, the SAD view deltas, and a change-level
  TRD only when a major technical route changes.
- `osp-prototype` runs only when a design question cannot be settled on paper;
  the validated decision goes to the change TRD/ADR and the prototype stays on
  `prototype/<K>-<slug>`.
- `osp-doc-review` checks all durable documents, including SAD-vs-latest-decision
  consistency, before the client decision.
- **Roundtable proposals**: (a) framing, when a real requirement or scope
  conflict appears that grill rounds cannot dissolve (scenario 1 in
  `../../osp-workflow/roundtable.md`); (b) architecture design, when two or
  more viable designs must be weighed before the ADR draft (scenario 2,
  `architect` + `engineer`); (c) before the one-way-door ticket opens, a
  stress test with the independent mode suggested (scenario 3). The worker lead
  must propose; the user decides; never a gate, never a ticket.
- One-way doors are decided by the client using the ADR plain-language summary;
  if rejected, return to design.

## Parent and child

- `osp-decompose` turns the accepted ADR/change TRD/SAD views and parent Spec
  into child Feature Ks with Spec skeletons, `covers`/`verify` traces, and a
  coverage matrix.
- The parent Spec holds the problem, goals, acceptance themes, child index, and
  integration criteria. The kanban row carries `parent`; the worker lead updates
  the parent Spec child index when a child changes status.
- Child Features are T-small or T-medium only. A child that grows to T-large
  means the decomposition failed; return to decomposition and split again.
- One parent branch (`feat/K<n>-<slug>`); children commit sequentially on it in
  parent-branch mode; the parent merges once at close. No per-child branch or
  per-child merge.

## Propagation and integrated acceptance

- `osp-propagate` updates the change-level TRD links, the SAD views and decision
  log, ADR links, docs index, and module map, then runs a stale-reference sweep.
- `osp-doc-review` runs again after propagation and before acceptance.
- `osp-integrated-acceptance` builds the parent evidence table, runs the full
  verification suite, checks the SAD/change-TRD updates, and prepares the
  merge+accept ticket. `osp-merge` performs the merge; the client accepts once.
- The parent closes only after all children are done, the parent Spec's
  integration criteria are checked, the living documents are updated, the docs
  index is rebuilt, and the client accepts the integrated result.
- The worker lead reports the parent work item, child ids, commit hashes,
  worklog paths, touches used versus budget, and remaining risks.

## Route checklist

- [ ] Triage recorded T-large, the architecture lane, budget, links, and
      capabilities.
- [ ] Parent Spec exists with integration criteria and an empty child index.
- [ ] Each grill card was presented by the PM worker lead (delivery single
      client interface); `presented_by` / `proxy` recorded; no subagent asked
      in chat.
- [ ] Grill answers are recorded in the shared note before the scan; at least 1,
      at most 10 rounds, each with at most 4 questions.
- [ ] At least one round recorded (or a parent framing inherited); the
      eight-category census is closed; the client confirmed the problem
      statement.
- [ ] The full-repo scan artifact exists, cites `file:line` evidence, has a
      receipt matching HEAD, and has no load-bearing `unknown`.
- [ ] UX/domain/codebase/architecture deltas are merged into the change-level
      TRD; the ADR(s) carry the plain-language summary; the SAD view deltas are
      proposed.
- [ ] If a prototype ran, its validated decision is in the change TRD/ADR and
      its branch pointer is recorded.
- [ ] `osp-doc-review` ran before the decision: SAD agrees with the latest
      decision, no ADR is missing the plain-language summary, no open
      Blocker/High.
- [ ] One-way-door decision recorded with the ADR summary; rejected decisions
      return to design.
- [ ] `osp-decompose` coverage is complete; child Ks are T-small/T-medium,
      carry `parent`, and have Spec skeletons; no pure refactor child.
- [ ] One parent branch; no per-child merge gates; child delivery used
      parent-branch mode.
- [ ] `osp-propagate` updated the change TRD (when one exists)/SAD views/decision log/ADR
      links/docs index/module map.
- [ ] Post-propagation `osp-doc-review` has no open Blocker/High.
- [ ] Integrated acceptance recorded with the SAD/change-TRD check; the router
      merged; the parent done gate passed.
- [ ] No server, database, console, or terminal CLI is started.

## Refs

- Entry: `../SKILL.md`
- Protocol: `../../osp-workflow/protocol.md`
- Roundtable triggers: `../../osp-workflow/roundtable.md`
- Size rubric: `../../osp-triage/triage.md`
- Agile child lane: `feature-agile.md`
- Lane skills: `osp-architecture-scan`, `osp-doc-review`, `osp-decompose`,
  `osp-propagate`, `osp-integrated-acceptance`
- Attention tickets: `/osp-attention`
