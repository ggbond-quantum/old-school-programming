# Bug Architecture Lane — T-large

This route is loaded by `osp-bug` after triage. It handles a Bug whose fix
changes module boundaries, data flow, or public contracts. The architecture
design procedure belongs to the architecture skills; this route defines the
sequence, the artifacts, the gates, and the human decisions.

## Stage table

| # | Stage | Owner | Artifact | Gate | Human |
|---|---|---|---|---|---|
| 1 | intake | AM | Parent Bug `K<n>`, size T-large, severity | intake | P0 notification |
| 2 | framing + parent Spec | r-analyst + client | Parent Bug Spec from `templates/bug-spec.md`; six framing items; `osp-problem-definition` only when the expectation is contested | framing | Yes, once |
| 3 | impact analysis | architect | `.osp/context/scans/K<n>-impact.md`: modules, data pipelines, blast radius, `file:line` | commit | No |
| 4 | mainline baseline | architect + engineer | `## Mainline baseline` in the parent Spec: build, critical entry smoke, core pipeline golden path | commit (+ P0 merge exception) | P0 containment only |
| 5 | full-repo scan | architect | `.osp/context/scans/K<n>-architecture-scan.md` plus receipt | scan | No |
| 6 | architecture design | architect | `osp-domain-modeling` / `osp-codebase-design` / `osp-architecture-design` (sole SAD/change-TRD writer); ADR(s) plus SAD/change-TRD deltas; `osp-prototype` only when a question cannot be settled on paper | commit | No |
| 7 | review ADR/TRD | reviewer | `## Review` plus worklog | review | No |
| 8 | decision | client | One-way-door ticket; ADR accepted | decision | Yes |
| 9 | decomposition | AM + architect | Child Bug Ks only (T-small/T-medium) with `parent`; parent Spec child index | commit | No |
| 10 | child delivery | each child's roles | Each child runs `bug-agile.md`; the baseline stays green after every child | per child | Child acceptance, batchable |
| 11 | propagation | architect / reviewer | TRD/ADR/docs index/module map updated | commit | No |
| 12 | integrated acceptance | AM + client | Baseline green plus observed behavior gone plus regression retained | merge+accept | Yes |
| 13 | writeback + close | AM / reviewer | Parent done gate | done | No |

## Impact analysis gate

The impact analysis runs **after framing, before the baseline and the full
scan**, and it is targeted, not a full-repo scan.

- **Scope**: the modules the failure touches, the data pipelines it crosses
  (entry → transform → store/output), the blast radius, persisted data or
  schemas, and any public contract that changes.
- **Output**: `.osp/context/scans/K<n>-impact.md`, with `file:line` evidence for
  every affected module and pipeline.
- **Gate**: the artifact exists, and it names the golden paths that become the
  mainline baseline. No impact analysis, no baseline.

## Mainline baseline gate

The baseline is the **minimal trunk contract**: the build, the critical
entry-point smoke checks, and the core data-pipeline golden path. It is not a new
artifact type; it is a section in the parent Bug Spec.

- **Output**: `## Mainline baseline` in the parent Spec with the exact commands
  and expected results.
- **Gate**: the baseline passes after every child delivery and at integrated
  acceptance. A child that breaks it is not done.
- **P0 containment**: when `main` is already red, a containment revert or
  fix-forward may merge without RED for the revert itself. Re-landing the fix
  still requires RED → GREEN, and review/acceptance are never skipped. The
  containment merge is the only exception to "one merge per parent" and counts
  against the T-large budget.

## Full-repo scan gate

The scan is mandatory and runs **after the impact analysis, before architecture
design**.

- **Scope**: repository tree, module boundaries, imports/coupling, data pipelines
  (entry → transform → store/output), schemas/config, entry points, tests, and
  existing ADRs/TRDs.
- **Tool**: TopoCodology (`topo graph` / `topo eval`) when available; otherwise a
  deterministic agent scan. Record what was scanned and what was skipped.
- **Output**: `.osp/context/scans/K<n>-architecture-scan.md`, with `file:line`
  evidence for every architectural assertion. Key findings (coupling hotspots,
  data pipeline map, affected modules, risks) are copied into the ADR/TRD.
- **Gate**: the scan artifact exists and the ADR/TRD cites its key findings. No
  scan, no architecture design. The AM checks the receipt; the architect owns the
  content.

## Architecture design and decision

- `osp-domain-modeling` runs when the decision changes the domain vocabulary;
  `osp-codebase-design` produces the module/seam delta; `osp-architecture-design`
  is the sole SAD/change-TRD writer and produces the spine, the NFR sweep, the component
  map, and the ADRs.
- `osp-prototype` runs only when a design question cannot be settled on paper;
  the validated decision goes to the TRD/ADR, and the prototype stays on
  `prototype/<K>-<slug>`.
- The reviewer checks the decision and the documents before the client sees
  them. One-way doors are decided by the client; if rejected, return to design.
- A defect's expected behavior is already fixed by framing; UX is not redesigned
  inside the Bug. New user-visible behavior is a Feature child.

## Parent and child

- The parent Bug Spec holds the root cause, acceptance criteria, mainline
  baseline, child index, and integration criteria.
- Child work items are **Bug only** (T-small or T-medium) and carry
  `parent: K<n>`. A child that grows to T-large means the decomposition failed;
  return to decomposition.
- New user-visible behavior is a Feature child (`parent=K<bug>`, `blocked_by`
  the scope-change framing decision), not a child Bug.
- One parent branch (`fix/K<n>-<slug>`); children commit sequentially on it; the
  parent merges once at close. No per-child merge gates.

## Propagation and integrated acceptance

- Propagation updates the TRD, ADR links, docs index, and module map; the
  reviewer checks conventions and stale references.
- The parent closes only after all children are done, the mainline baseline is
  green, the parent Spec's integration criteria are checked, the living documents
  are updated, the docs index is rebuilt, and the client accepts the integrated
  result.
- The AM reports the parent work item, child ids, commit hashes, worklog paths,
  touches used versus budget (3 without P0 containment, 4 with it), and
  remaining risks.

## AM checklist

- [ ] Triage recorded T-large, severity, the architecture lane, budget, links,
      and capabilities.
- [ ] Parent Bug Spec exists with the root cause, integration criteria, and an
      empty child index.
- [ ] Framing records the expectation source; contested expectations went
      through `osp-problem-definition`.
- [ ] Impact analysis exists with `file:line` evidence and names the golden
      paths for the baseline.
- [ ] `## Mainline baseline` exists with commands and expected results.
- [ ] The full-repo scan artifact exists and is referenced by the ADR/TRD.
- [ ] The architecture deltas were produced by the design skills; one SAD/change-TRD writer.
- [ ] ADR/TRD reviewed before the client decision.
- [ ] One-way-door decision recorded; rejected decisions return to design.
- [ ] Child Ks are Bug only, T-small/T-medium, carry `parent`, and have Specs
      (or `.osp/plan.md` for T-small).
- [ ] One parent branch; no per-child merge gates; the baseline stayed green
      after every child.
- [ ] P0 containment, if used, is recorded and counted in the budget.
- [ ] Propagation updated the TRD/ADR/docs index/module map.
- [ ] Integrated acceptance recorded; parent done gate passed.
- [ ] No server, database, console, or terminal CLI is started.

## Refs

- Entry: `../SKILL.md`
- Protocol: `../../osp-workflow/protocol.md`
- Size rubric: `../../osp-triage/triage.md`
- Agile child lane: `bug-agile.md`
- Bug Spec template: `templates/bug-spec.md`
- Attention tickets: `/osp-attention`
