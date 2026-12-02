# Feature Architecture Lane — T-large

This route is loaded by `osp-workflow` after triage. It handles a Feature that
changes module boundaries, data flow, or public contracts. The architecture
design procedure itself belongs to the separate architecture skill; this route
defines the sequence, the artifacts, the gates, and the human decisions.

## Stage table

| # | Stage | Owner | Artifact | Gate | Human |
|---|---|---|---|---|---|
| 1 | intake | AM | Parent work item `K<n>`, size T-large, route architecture | intake | No |
| 2 | product definition | PM | Update the living PRD `features.md` + `roadmap.md` | commit | No |
| 3 | requirement analysis | r-analyst | Parent Spec: problem, goals, acceptance themes, child index, integration criteria | commit | No |
| 4 | framing | AM + client | Framing ticket: problem, boundaries, acceptance themes | framing | Yes, once |
| 5 | full-repo scan | architect | `.osp/context/architecture-scan.md` + scan receipt | scan | No |
| 6 | architecture design | architect | ADR(s) + living TRD `architecture.md` / `conventions.md` + module design | commit | No |
| 7 | review ADR/TRD | reviewer | `## Review` section in the ADR/TRD + worklog | review | No |
| 8 | decision | client | One-way-door ticket; ADR accepted | decision | Yes |
| 9 | decomposition | AM + architect | Child Feature Ks + child Specs + board `parent` + parent Spec child index | commit | No |
| 10 | child delivery | each child's roles | Child runs `feature-agile.md` (T-small / T-medium only) | per child | Child acceptance, batchable |
| 11 | propagation | architect / reviewer | TRD / ADR / docs index / module map updated | commit | No |
| 12 | integrated acceptance | AM + client | One merge+accept ticket; parent integration criteria | merge+accept | Yes |
| 13 | writeback + close | AM / reviewer | Parent done gate | done | No |

## Full-repo scan gate

The scan is mandatory and runs **after framing, before architecture design**.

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

- The architect produces one or more ADRs and updates the living TRD. The
  reviewer checks the decision and the document before the client sees it.
- One-way doors are decided by the client in a decision ticket. If rejected,
  return to design; do not decompose.
- The design procedure (options, invariants, trade-offs) belongs to the external
  architecture skill. This route only requires the artifacts and the gates.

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
- [ ] Framing answer is recorded before the scan.
- [ ] The full-repo scan artifact exists, cites `file:line` evidence, and is
      referenced by the ADR/TRD.
- [ ] ADR/TRD reviewed before the client decision.
- [ ] One-way-door decision recorded; rejected decisions return to design.
- [ ] Child Ks are T-small/T-medium, carry `parent`, and have Specs.
- [ ] One parent branch; no per-child merge gates.
- [ ] Propagation updated the TRD/ADR/docs index/module map.
- [ ] Integrated acceptance recorded; parent done gate passed.
- [ ] No server, database, console, or terminal CLI is started.

## Refs

- Entry: `../SKILL.md`
- Protocol: `../protocol.md`
- Size rubric: `../triage.md`
- Agile child lane: `feature-agile.md`
- Attention tickets: `/osp-attention`
