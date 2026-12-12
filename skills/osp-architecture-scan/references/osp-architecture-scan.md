---
name: osp-architecture-scan
description: 'Scan the repository for architecture decisions: full-repo, targeted impact, or greenfield recon evidence with file:line, friction points, and an honest receipt. Not for code review, design decisions, or implementation.'
---

# OSP Architecture Scan

## Purpose

Produce an evidence-bearing map of the repository for architecture decisions,
or a targeted impact map for a Bug. The scan answers "what is here and how does
it fit together" — it does not decide what to build.

## When / When not

Use for:

- a Feature T-large item before architecture design (`full` mode);
- a Bug T-large item after framing (`impact` mode) and before architecture
  design (`full` mode);
- an MVP item after the scope gate and before architecture design
  (`greenfield` mode);
- a design question that needs a repository fact.

Do not use for code review, a quick file lookup, implementation, or a product
decision.

## Inputs

- `K<n>`, the route, and the parent Spec.
- The PRD, SAD, ADRs, and existing change TRDs.
- The repository at HEAD and `.osp/context/` digests.
- For `impact`, the Bug framing and the reported failure path.
- For `greenfield`, the living PRD, the MVP scope, the repository tree, the
  toolchain, external dependencies, reference implementations, and the client's
  constraints. There is no product code to read.

## Procedure

1. Record the HEAD SHA, the mode (`full`, `impact`, or `greenfield`), and the
   intended scope.
2. Dispatch an independent read-only subagent; this is mandatory when the
   capability exists. Give it the scope, the question list, and the output
   contract. Do not give it the intended conclusion. Without a subagent, run
   the same scan in the main agent under a read-only discipline and record
   `no subagent capability`.
3. `full` mode: map the repository tree, modules, imports/coupling, data
   pipelines (entry -> transform -> store/output), schemas/config, entry
   points, tests, existing SAD views, the decision log, ADRs, and change TRDs.
   Record friction points: where understanding a concept requires jumping
   across modules, where an interface is nearly as complex as its
   implementation, where a hidden side effect breaks locality, where a seam is
   crossed, and which areas are hard to test. Use git history only as a
   hotspot signal, never as proof.
4. `impact` mode: map the affected modules, the pipelines the failure crosses,
   the blast radius, persisted data or schemas, public contracts that change,
   and the golden paths that become the mainline baseline.
5. `greenfield` mode: there is no product code. Inventory the repository state,
   the existing documents, the toolchain and its versions, external
   dependencies, reference implementations, the client's constraints, and the
   explicit unknowns. Every claim cites a reachable source (a file path, a
   document, a URL, or a toolchain command output). Do not invent an import
   graph or a module map; the codebase design happens in
   `osp-codebase-design` blank-slate mode after this recon.
6. Verify every load-bearing claim at `file:line` and record the verification
   in the receipt. A dynamic import or a subprocess call is not turned into a
   static edge. Mark skipped paths and unknowns.
7. Write the artifact and its receipt.

## Artifact shape

The full scan writes:

```markdown
# Architecture scan — K<n>

## Scope
## Repository map
## Module boundaries and coupling
## Data pipelines
## Schemas and config
## Entry points
## Tests
## Existing SAD views, decision log, ADRs, and change TRDs
## Friction points
## Coupling hotspots
## Affected modules
## Risks and unknowns
## Receipt
```

The impact scan writes:

```markdown
# Impact analysis — K<n>

## Affected modules
## Pipelines crossed
## Blast radius
## Persisted data and schemas
## Public contracts
## Golden paths for the baseline
## Risks and unknowns
## Receipt
```

The greenfield recon writes:

```markdown
# Greenfield architecture recon — K<n>

## Repository state
## Documents and product intent
## Toolchain and environment
## External dependencies and reference implementations
## Constraints
## Unknowns
## Receipt
```

The greenfield receipt declares `product_code: none` and lists the sources
used (documents, toolchain commands, references). It does not claim a module
map or an import graph.

Every artifact ends with:

```markdown
## Receipt

- commit: <HEAD sha>
- generated: <ISO-8601 timestamp>
- mode: full | impact | greenfield
- scope: <paths and directories scanned>
- skipped: <path — reason> (or "none")
- method: subagent | main-agent-read-only
- subagent: <id or none>
- token_cost: <approximate number or unknown>
- freshness: <HEAD sha at write time>
- evidence_count: <number of file:line assertions>
```

## Outputs

- `.osp/context/scans/K<n>-architecture-scan.md`
- `.osp/context/scans/K<n>-impact.md`
- `.osp/context/scans/K<n>-greenfield.md`

## Gates

The scan gate: the artifact exists, every architectural assertion has
`file:line`, skipped items are recorded, the receipt matches HEAD, and no
load-bearing assertion is unknown. No scan, no architecture design. In
`greenfield` mode, every claim instead cites a reachable source, the receipt
declares `product_code: none`, and the unknowns are explicit; a missing import
graph is expected, not a failure.

## Failure and stop rules

- A subagent failure falls back to the read-only main agent and records the
  degradation.
- A repository that is too large is scanned in bounded groups with the skipped
  groups recorded.
- A dynamic or generated path that cannot be verified is marked `unknown`, not
  guessed.
- A load-bearing `unknown` blocks architecture design.
- A repository with no product code is the `greenfield` case, not a failure;
  the recon records the constraints and unknowns instead of inventing code
  facts.

## Done and evidence

Show the artifact path, mode, scope, evidence count, skipped list, receipt,
hotspot list, and affected modules. For `greenfield`, show the sources, the
constraints, and the explicit unknowns instead of hotspots and modules.

## Boundaries

- No design decisions, code changes, test runs, or implementation.
- No invented edges and no conclusion without evidence.
- No external analyser dependency and no network call.
- No Handoff section; routing belongs to the role preflight and
  `.osp/capabilities.md`.
