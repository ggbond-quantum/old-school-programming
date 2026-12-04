# Feature Architecture Lane — T-large

This route is loaded by `osp-workflow` after triage. It handles a Feature that
changes module boundaries, data flow, or public contracts. The architecture
design procedure itself belongs to the separate architecture skill; this route
defines the sequence, the artifacts, the gates, and the human decisions.

## Stage table

| # | Stage | Owner | Artifact | Gate | Human |
|---|---|---|---|---|---|
| 1 | intake | AM | Parent work item `K<n>`, size T-large, route architecture | intake | No |
| 2 | problem definition | PM + r-analyst | `osp-problem-definition`: PM Socratic + brainstorming/deep-recon; r-analyst grill up to 10 rounds; parent Spec + PRD | commit + framing tickets | Up to 10 rounds (<=4 questions each) |
| 3 | full-repo scan | architect | `.osp/context/architecture-scan.md` + scan receipt | scan | No |
| 4 | UX contract | ux-designer | `osp-ux`: PRD `user-flows.md` / `features.md`; SAD/change-TRD delta proposals | commit | No |
| 5 | domain model | architect | `osp-domain-modeling`: `docs/CONTEXT.md` + TRD glossary delta | commit | No |
| 6 | codebase design | architect | `osp-codebase-design`: TRD module/seam map + conventions delta | commit | No |
| 7 | architecture design | architect | `osp-architecture-design`: TRD spine + NFR sweep + component map + ADR(s) | commit | No |
| 8 | prototype (conditional) | engineer / architect | `osp-prototype`: throwaway branch + validated decision in TRD/ADR | decision captured | No |
| 9 | review | reviewer | review verdict on ADR/TRD/UX/domain/codebase consistency | review | No |
| 10 | decision | client | One-way-door ticket; ADR accepted | decision | Yes |
| 11 | decomposition | AM + architect | Child Feature Ks + child Specs + board `parent` + parent Spec child index | commit | No |
| 12 | child delivery | each child's roles | Child runs `feature-agile.md` (T-small / T-medium only); multi-ticket child Specs use `osp-implement-spec` | per child | Child acceptance, batchable |
| 13 | propagation | architect / reviewer | TRD / ADR / docs index / module map updated | commit | No |
| 14 | integrated acceptance | AM + client | One merge+accept ticket; parent integration criteria | merge+accept | Yes |
| 15 | writeback + close | AM / reviewer | Parent done gate | done | No |

## Full-repo scan gate

The scan is mandatory and runs **after the problem-definition stage, before architecture design**.

- **Scope**: repository tree, module boundaries, imports/coupling, data pipelines
  (entry -> transform -> store/output), schemas/config, entry points, tests, and
  existing ADRs/TRDs.
- **Tool**: TopoCodology (`topo graph` / `topo eval`) when available; otherwise a
  deterministic agent scan. Record what was scanned and what was skipped.
- **Output**: `.osp/context/architecture-scan.md`, with `file:line` evidence for
  every architectural assertion. Key findings (coupling hotspots, data pipeline
  map, affected modules, risks) are copied into the ADR/TRD.
- **Gate**: the scan artifact exists and the ADR/TRD cites its key findings. No
  scan, no architecture design. The AM checks the receipt; the architect owns the
  content.

## Architecture design and decision

- `osp-ux` produces the UX contract (when user-visible); `osp-domain-modeling`
  produces `docs/CONTEXT.md` and the glossary delta; `osp-codebase-design`
  produces the module/seam delta; `osp-architecture-design` is the sole TRD
  writer and produces the spine, the NFR sweep, the component map, and the ADRs.
- `osp-prototype` runs only when a design question cannot be settled on paper;
  the validated decision goes to the TRD/ADR and the prototype stays on
  `prototype/<K>-<slug>`.
- The reviewer checks the decision and the documents before the client sees
  them. One-way doors are decided by the client; if rejected, return to design.

## Parent and child

- The parent Spec holds the problem, goals, acceptance themes, child index, and
  integration criteria. Child Specs hold their own acceptance criteria and carry
  `parent: K<n>` in front-matter.
- The kanban row carries `parent`; the AM updates the parent Spec child index
  when a child changes status.
- Child Features are T-small or T-medium only. A child that grows to T-large
  means the decomposition failed; return to decomposition and split again.
- One parent branch; children commit sequentially on it; the parent merges once
  at close.

## Propagation and integrated acceptance

- Propagation updates the TRD, ADR links, docs index, and module map; the
  reviewer checks conventions and stale references.
- The parent closes only after all children are done, the parent Spec's
  integration criteria are checked, the living documents are updated, the docs
  index is rebuilt, and the client accepts the integrated result.
- The AM reports the parent work item, child ids, commit hashes, worklog paths,
  touches used versus budget, and remaining risks.

## AM checklist

- [ ] Triage recorded T-large, the architecture lane, budget, links, and
      capabilities.
- [ ] Parent Spec exists with integration criteria and an empty child index.
- [ ] Grill answers are recorded in the shared note before the scan; at most 10
      rounds, each with at most 4 questions.
- [ ] The full-repo scan artifact exists, cites `file:line` evidence, and is
      referenced by the ADR/TRD.
- [ ] UX/domain/codebase/architecture deltas are merged; the NFR sweep and the
      component map are present.
- [ ] If a prototype ran, its validated decision is in the TRD/ADR and its
      branch pointer is recorded.
- [ ] ADR/TRD reviewed before the client decision.
- [ ] One-way-door decision recorded; rejected decisions return to design.
- [ ] Child Ks are T-small/T-medium, carry `parent`, and have Specs.
- [ ] One parent branch; no per-child merge gates.
- [ ] Propagation updated the TRD/ADR/docs index/module map.
- [ ] Integrated acceptance recorded; parent done gate passed.
- [ ] No server, database, console, or terminal CLI is started.

## Refs

- Entry: `../SKILL.md`
- Protocol: `../../osp-workflow/protocol.md`
- Size rubric: `../../osp-triage/triage.md`
- Agile child lane: `feature-agile.md`
- Attention tickets: `/osp-attention`
