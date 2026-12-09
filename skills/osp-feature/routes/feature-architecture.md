# Feature Architecture Lane — T-large

This route is loaded by `osp-feature` after triage. It handles a Feature that
changes module boundaries, data flow, or public contracts. The architecture
design procedure belongs to the architecture skills; this route defines the
sequence, the artifacts, the gates, and the human decisions.

## Stage table

| # | Stage | Owner | Artifact | Gate | Human |
|---|---|---|---|---|---|
| 1 | intake | front role | Parent work item `K<n>`, size T-large, route architecture | intake | No |
| 2 | problem definition | pm | `osp-problem-definition`: PM Socratic + brainstorming/deep-recon; grill up to 10 rounds; parent Spec + PRD | commit + framing tickets | Up to 10 rounds (<=4 questions each) |
| 3 | full-repo scan | architect | `osp-architecture-scan` mode `full`: `.osp/context/scans/K<n>-architecture-scan.md` + receipt | scan | No |
| 4 | UX contract | ux-designer | `osp-ux`: PRD `user-flows.md` / `features.md`; SAD/change-TRD delta proposals | commit | No |
| 5 | domain model | architect | `osp-domain-modeling`: `docs/CONTEXT.md` + SAD/change-TRD delta | commit | No |
| 6 | codebase design | architect | `osp-codebase-design`: change-TRD module/seam delta + SAD view proposal | commit | No |
| 7 | architecture design | architect | `osp-architecture-design`: change-level TRD + ADR(s) with plain-language summary + SAD view deltas | commit | No |
| 8 | prototype (conditional) | engineer / architect | `osp-prototype`: throwaway branch + validated decision in the change TRD/ADR | decision captured | No |
| 9 | design review | reviewer | `osp-doc-review`: `## Document review` (SAD/ADR/change TRD consistency) | design review | No |
| 10 | decision | client | One-way-door ticket; ADR accepted; plain-language summary referenced | decision | Yes |
| 11 | decomposition | front role + architect | `osp-decompose`: child Feature Ks + child Spec skeletons + parent child index + board `parent` | decomposition | No |
| 12 | child delivery | each child's roles | Child runs `feature-agile.md` with `osp-build` / `osp-implement-spec` parent-branch mode (T-small / T-medium only) | per child | Child acceptance, batchable |
| 13 | propagation | architect | `osp-propagate`: change TRD / SAD views + decision log / ADR links / docs index / module map updated | propagation | No |
| 14 | post-propagation review | reviewer | `osp-doc-review`: second `## Document review` verdict | design review | No |
| 15 | integrated acceptance | front role + client | `osp-integrated-acceptance` + `osp-merge`: evidence table, SAD/change-TRD check, one merge+accept ticket | integrated acceptance + merge | Yes |
| 16 | writeback + close | front role / reviewer | Parent done gate | done | No |

The owning role presents every framing grill card in `direct`; in `relay` PM
presents its own round and relays a subagent's round verbatim (`proxy: true`).
A subagent without a channel or the host card returns the round instead of
asking in chat.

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
  design. The AM checks the receipt; the architect owns the content.

## Architecture design and decision

- `osp-ux` produces the UX contract (when user-visible);
  `osp-domain-modeling` produces `docs/CONTEXT.md` and the glossary delta;
  `osp-codebase-design` produces the module/seam delta;
  `osp-architecture-design` is the sole change-TRD/SAD writer and produces the
  change-level TRD, the ADR(s) with the mandatory plain-language summary, and
  the SAD view deltas.
- `osp-prototype` runs only when a design question cannot be settled on paper;
  the validated decision goes to the change TRD/ADR and the prototype stays on
  `prototype/<K>-<slug>`.
- `osp-doc-review` checks all durable documents, including SAD-vs-latest-decision
  consistency, before the client decision.
- **Roundtable proposals**: (a) framing, when a real requirement or scope
  conflict appears that grill rounds cannot dissolve (scenario 1 in
  `../../osp-workflow/roundtable.md`); (b) architecture design, when two or
  more viable designs must be weighed before the ADR draft (scenario 2,
  `architect` + `dev`/`engineer`); (c) before the one-way-door ticket opens, a
  stress test with the independent mode suggested (scenario 3). The AM must
  propose; the user decides; never a gate, never a ticket.
- One-way doors are decided by the client using the ADR plain-language summary;
  if rejected, return to design.

## Parent and child

- `osp-decompose` turns the accepted ADR/change TRD/SAD views and parent Spec
  into child Feature Ks with Spec skeletons, `covers`/`verify` traces, and a
  coverage matrix.
- The parent Spec holds the problem, goals, acceptance themes, child index, and
  integration criteria. The kanban row carries `parent`; the front role updates the
  parent Spec child index when a child changes status.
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
- The AM reports the parent work item, child ids, commit hashes, worklog paths,
  touches used versus budget, and remaining risks.

## Front-role checklist

- [ ] Triage recorded T-large, the architecture lane, budget, links, and
      capabilities.
- [ ] Parent Spec exists with integration criteria and an empty child index.
- [ ] Each grill card was presented by its owner in `direct`, or by PM in
      `relay` (`proxy: true` when PM relays another role); `presented_by` /
      `proxy` recorded; no subagent asked in chat.
- [ ] Grill answers are recorded in the shared note before the scan; at most 10
      rounds, each with at most 4 questions.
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
- [ ] `osp-propagate` updated the change TRD/SAD views/decision log/ADR
      links/docs index/module map.
- [ ] Post-propagation `osp-doc-review` has no open Blocker/High.
- [ ] Integrated acceptance recorded with the SAD/change-TRD check; parent done
      gate passed.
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
