---
id: spec-2026-12-06-mvp-workflow-design
type: spec
work_item: K71
status: satisfied
supersedes: null
owner: architect
created: 2026-12-06
---

# Spec: MVP workflow — seventh type, greenfield design and delivery

- Date: 2026-12-06
- Status: satisfied (implemented 2026-12-06)
- traces_to: ADR
  [MVP as the seventh OSP workflow](../adr/2026-12-06-mvp-as-seventh-workflow.md);
  SAD [05](../sad/05_building_block_view.md),
  [06](../sad/06_runtime_view.md), [09](../sad/09_architecture_decisions.md)
- Tech refs: `skills/osp-mvp/`, `skills/osp-triage/`, `skills/osp-workflow/`,
  `skills/osp-architecture-scan/`, `skills/osp-codebase-design/`,
  `skills/osp-architecture-design/`, `skills/osp-integrated-acceptance/`,
  `scripts/osp_sad_check.py`, `scripts/osp_board.py`, `templates/sad/`,
  `templates/prd/`, `docs/README.md`

## Background

The six existing workflows assume an existing codebase. The Feature
architecture lane starts with a full-repository scan and designs deltas against
an existing SAD; Architecture writes a decision without delivery; every route
assumes a PRD, a test suite, or a version already exists. A client who wants to
build a first product from an empty repository has no OSP path.

This Spec adds the seventh type `mvp`: design the MVP, write its SAD, and
deliver it. It reuses the T-large architecture lane's evidence chain and the
Feature child-delivery machinery, and adds only one skill plus four modes on
existing skills. The full product and architecture documents are produced from
the canonical templates, not invented.

The decision itself is recorded in the ADR; this Spec pins the implementation
contract and the acceptance criteria.

## Goals and non-goals

**Goals**

- Give a first product a defined path from an empty repository to a runnable,
  demonstrable MVP.
- Produce a living PRD, a living SAD, a change TRD, ADR(s), and parent/child
  Specs that agree with the delivered code.
- Reuse the existing T-large scan, design, review, decomposition, delivery,
  propagation, and acceptance machinery.
- Keep the six existing routes behaviourally unchanged.
- Keep the client's attention to four decision points.

**Non-goals**

- Brownfield SAD bootstrap (existing code without a SAD). That needs a
  full-repository scan and describes an existing system; it is a separate
  future work item.
- Deployment, hosting, monitoring, or a production launch. Those are Features
  after MVP acceptance.
- A new document type, a new size rubric, or a new execution stack.
- Changing another route's attention accounting.
- Fixing the pre-existing `refactor` omission in `scripts/osp_board.py` TYPES;
  that is a separate Bug (the MVP change only adds `mvp`).

## Entry boundary

| Situation | Type | Why |
|---|---|---|
| No runnable product code, no accepted product SAD | `mvp` | The first product and its first SAD must be created together. |
| Runnable product code exists | `feature` | Existing behaviour changes; the architecture lane can scan it. |
| An accepted product SAD exists | `feature` or `bug` | The system already has architecture truth; this is a normal change. |
| No code, only a structural decision | `architecture` | No product is delivered. |
| A hypothesis or measurement | `experiment` | No product code is delivered. |

Entry checks, all required:

- `.osp/` exists (run `/osp-init` first).
- No runnable product code in the repository; a `prototype/<K>-<slug>` branch
  does not count as product code.
- No accepted product SAD under `docs/sad/`.

If any check fails, triage refuses `mvp` and names the correct route.

## Size, gates, and attention budget

The route is always T-large. No MVP-specific five-signal rubric is added; a
new product already hits at least three T-large Feature signals (product scope,
new subsystem, architecture uncertainty). Re-grading to T-medium/T-small is not
allowed; such a request belongs to Feature.

| Gate | Moment | Client decision | Artifact |
|---|---|---|---|
| G1 | After problem definition | Confirm the problem, boundaries, and MVP intent | Parent Spec framing section + PRD `business.md` |
| G2 | After MVP scope | Approve the in/out list, success metric, and demo path | PRD `features.md`/`roadmap.md` + parent Spec acceptance themes |
| G3 | After design review | Decide the one-way doors: stack, storage, deployment, public contracts; approve SAD `0.1.0` | ADR(s) with plain-language summary + SAD summary |
| G4 | After integrated acceptance | Accept the MVP and approve the single merge | Evidence table + merge+accept ticket |

Attention budget row for triage:

| Type | Framing | Decision | Merge | Acceptance | Total |
| mvp | 1 (grill ≤6 rounds) | 2 (G2 scope, G3 architecture) | 0 (folded into G4) | 1 (G4) | 4 |

Grill rounds are dialogue inside the G1 ticket, not separate gates. This
accounting is scoped to the MVP route; the other routes keep their rules.

## Stage table

| # | Stage | Owner | Artifact | Gate | Human |
|---|---|---|---|---|---|
| 1 | intake | AM | `K<n>`, type `mvp`, T-large, entry checks, four-gate budget | intake | No |
| 2 | problem definition | PM + r-analyst | `osp-problem-definition` (Socratic + conditional brainstorming/deep-recon); grill ≤6 rounds, ≤4 questions each; living PRD six files; parent Spec skeleton | commit + G1 | Yes (G1) |
| 3 | MVP scope | PM + r-analyst | In/out list, success metric, demo path → PRD `features.md`/`roadmap.md` + parent Spec acceptance themes | commit + G2 | Yes (G2) |
| 4 | greenfield recon | architect | `osp-architecture-scan` mode `greenfield`: repository, documents, toolchain, external dependencies, reference implementations, constraints, unknowns; receipt; no invented import graph | scan | No |
| 5 | UX contract (conditional) | ux-designer | `osp-ux` only when the MVP has a user-visible interface → PRD `user-flows.md`/`features.md` | commit | No |
| 6 | domain model | architect | `osp-domain-modeling` → `docs/CONTEXT.md` + SAD delta proposal | commit | No |
| 7 | initial codebase design | architect | `osp-codebase-design` blank-slate mode → module map and seams → SAD 05/08 + TRD module chapter | commit | No |
| 8 | architecture bootstrap | architect | `osp-architecture-design` bootstrap mode → SAD twelve sections + `index.md` + `views/data-and-state.md` at `0.1.0`; full change TRD; ADR(s) with plain-language summary; decision-log seed | commit | No |
| 9 | design review | reviewer | `osp-doc-review`: SAD/PRD/TRD/ADR consistency and the plain-language summary; no open Blocker/High | design review | No |
| 10 | architecture decision | client | One-way-door ticket referencing the ADR summary and the SAD `0.1.0` | decision (G3) | Yes |
| 11 | decomposition | AM + architect | `osp-decompose`: one foundation child + 2–5 vertical-slice children, total ≤6; child Spec skeletons; parent child index; board `parent` | decomposition | No |
| 12 | child delivery | each child's roles | `feature-agile.md` + `osp-build`/`osp-implement-spec` parent-branch mode; foundation first; verification stays green | per child | No |
| 13 | propagation | architect | `osp-propagate`: SAD views/decision log, PRD, TRD, ADR links, docs index, module map; stale-reference sweep | propagation | No |
| 14 | post-propagation review | reviewer | `osp-doc-review` second verdict | design review | No |
| 15 | integrated acceptance | AM + client | `osp-integrated-acceptance` mvp mode + `osp-merge`: evidence table, full suite, clean-environment quickstart, SAD/PRD consistency, `osp_sad_check`, docs index check, client demo; one merge | acceptance + merge (G4) | Yes |
| 16 | writeback and close | AM / reviewer | Parent done gate | done | No |

## Documents and versioning

| Artifact | Location | Contract |
|---|---|---|
| PRD | `docs/prd/` | Living six files; `type: prd`, `version: 0.1.0`, `applies_to: 0.1.0`; one revision-history row per update |
| SAD | `docs/sad/` | Living twelve sections + `index.md` + `views/data-and-state.md`; `type: sad`, `version: 0.1.0`, `applies_to: 0.1.0`; every section marks known / assumed / unknown; `09` is seeded with the MVP ADR; `06` traces the walking skeleton |
| Change TRD | `docs/trd/<date>-<slug>/` | Full tier chapter directory; technical requirements not already carried by the SAD |
| ADR | `docs/adr/<date>-<slug>.md` | At least one MVP architecture baseline; accepted status; mandatory plain-language summary |
| Parent Spec | `docs/specs/<date>-mvp-<slug>.md` | Primary document; MVP scope checklist, acceptance themes, child index, integration criteria |
| Child Specs | `docs/specs/<date>-<slug>.md` | One per child Feature; checkable criteria |
| Glossary | `docs/CONTEXT.md` | Domain terms and bounded contexts |

Version source: the foundation child creates a root `VERSION` file containing
`0.1.0`. `osp_sad_check.py` reads, in order, the root `VERSION`, then
`scripts/version.py`, then the shipped OSP version. The SAD and PRD version
pair must match the root `VERSION`.

## Architecture modes

| Skill | Mode | Behaviour |
|---|---|---|
| `osp-architecture-scan` | `greenfield` | Inventory the repository tree, documents, toolchain versions, external dependencies, reference implementations, constraints, and explicit unknowns. Every assertion carries a reachable source; when no product code exists the receipt says so. No fake import graph. |
| `osp-codebase-design` | blank-slate | Design the initial module map, seams, and dependency direction from the SAD/PRD; no existing-code analysis. Output is a SAD 05/08 proposal and a TRD module chapter. |
| `osp-architecture-design` | bootstrap | Create the SAD from `templates/sad/` instead of editing deltas; seed the decision log with the MVP ADR; write the change TRD; act as the sole SAD/TRD writer; produce the plain-language summary before G3. |
| `osp-integrated-acceptance` | mvp | Build the parent evidence table; run the full suite; run the README quickstart from a clean environment; check SAD/PRD consistency, `osp_sad_check`, and the docs index; prepare the single merge+accept ticket. |

`osp-ux` runs only when the MVP has a user-visible interface.
`osp-problem-definition`, `osp-domain-modeling`, `osp-doc-review`,
`osp-decompose`, `osp-build`, `osp-implement-spec`, `osp-tdd`, `osp-propagate`,
and `osp-merge` are reused unchanged.

## Decomposition and foundation child

`osp-decompose` constraints for this route:

- Exactly one foundation child, created first.
- Two to five vertical-slice children after it; six children in total at most.
- Every child is a Feature and T-small or T-medium; a child that grows to
  T-large means the decomposition failed and must be split again.
- Children carry `parent: K<n>`; the parent Spec holds the child index and the
  integration criteria; one parent branch; one merge.

Foundation child acceptance:

- Repository scaffold and dependency manifest.
- A runnable test framework with at least one passing smoke test.
- Lint and format commands.
- A reproducible local verify command that later children can reuse.
- CI configuration (a local equivalent is enough; remote CI is optional).
- Root `VERSION` file at `0.1.0`.
- A hello-world-level runnable entry point.
- A README quickstart that works from a clean environment.

Deployment, hosting, monitoring, and a separate demo script are out of scope
for the foundation. The README quickstart is the demo path.

## Done definition

The parent row moves to `done` only when all of the following hold:

1. The walking skeleton runs.
2. Every in-scope capability is demonstrable through a real entry point (CLI,
   HTTP, UI, or a library's public API), not only a test path.
3. All tests pass.
4. A clean environment follows the README quickstart in one attempt.
5. The SAD and PRD agree with the implementation; `osp_sad_check.py` and the
   docs index check pass.
6. No Blocker or High is open.
7. The client personally runs the demo path and accepts the MVP.
8. All children are `done`, the parent Spec's integration criteria are checked,
   and the parent branch is merged once.

## Failure and degradation

| Condition | Response |
|---|---|
| Product code already exists | Refuse `mvp`; triage as Feature. |
| An accepted product SAD exists | Refuse `mvp`; triage as Feature or Bug. |
| `.osp/` is missing | Run `/osp-init` first. |
| The client wants deployment or hosting inside the MVP | Keep it out; create a Feature after acceptance. |
| A child grows to T-large | Decomposition failed; split it again. |
| No subagent is available for the greenfield recon | The main agent runs read-only and records the degradation. |
| The SAD version cannot be read from the project | The check falls back to `scripts/version.py`, then the OSP version, and records the fallback in the receipt. |
| The client is silent at G2, G3, or G4 | Block; never auto-approve. |
| The SAD and the code disagree at acceptance | Block; the architect corrects the SAD first. |
| The README quickstart fails from a clean environment | MVP is not done; fix the foundation or the affected child. |

## Skill and file changes

| File | Change |
|---|---|
| `skills/osp-mvp/SKILL.md` | New entry: trigger, entry boundary, first step, route, gates, boundaries. |
| `skills/osp-mvp/routes/mvp-greenfield.md` | New sixteen-stage table, gate rules, foundation/decomposition rules, checklist. |
| `skills/osp-triage/SKILL.md` | Add the `mvp` type row, routing row, four-touch budget row, and entry-check rules. |
| `skills/osp-triage/triage.md` | Add the MVP entry checklist; no new size rubric. |
| `skills/osp-workflow/SKILL.md` | Seven workflows; `mvp` primary-document line. |
| `skills/osp-help/SKILL.md` | Seven workflows and the `MV` menu; remove the "never invent a seventh" contradiction. |
| `roles/am/role.toml` | Add the `MV` menu entry. |
| `skills/osp-doc/SKILL.md` | MVP document set and SAD-bootstrap pointer. |
| `skills/osp-architecture-scan/SKILL.md` | `greenfield` mode. |
| `skills/osp-codebase-design/SKILL.md` | blank-slate mode. |
| `skills/osp-architecture-design/SKILL.md` | bootstrap mode. |
| `skills/osp-integrated-acceptance/SKILL.md` | `mvp` mode. |
| `scripts/osp_sad_check.py` | Read the root `VERSION` before `scripts/version.py`. |
| `scripts/osp_board.py` | Add `mvp` to `TYPES`. |
| `docs/README.md` | Seven workflows; MVP route; SAD version order. |
| `docs/sad/01,03,05,06,09,12` | Seven work types; MVP lifecycle; decision log entry. |
| `docs/prd/features.md` | Six → seven workflows. |
| Tests | Update the six-workflow assertions; add MVP route, board type, and SAD-version-order tests. |

Not changed: the six existing routes' stage tables, attention rules, and
evidence contracts; no new document type; no server, database, console, or
terminal CLI.

## Test and implementation plan

1. Write the `osp-mvp` entry and the `mvp-greenfield.md` route.
2. Add the four modes to the architecture, codebase-design,
   architecture-design, and integrated-acceptance skills.
3. Update triage, the workflow core, help, doc, README, and the SAD/PRD views
   from six to seven.
4. Extend `osp_sad_check.py` (root `VERSION` first) and `osp_board.py`
   (`mvp` in `TYPES`); add tests for both.
5. Add `tests/test_osp_mvp_route.py` covering the entry boundary, the sixteen
   stages, the four gates, the decomposition limits, the foundation contract,
   and the done definition.
6. Update `tests/test_osp_help.py` and the six-workflow assertions in
   `tests/test_osp_refactor_route.py`; keep the existing suites green.
7. Run `python -m pytest -q`, `python scripts/osp_docs_index.py rebuild` and
   `check`, and `python scripts/osp_sad_check.py`; record the evidence.
8. Run a tabletop on a synthetic empty repository: intake → G1 → G2 → recon →
   SAD/TRD/ADR → G3 → decomposition → foundation → one slice → G4, and record
   it in this Spec.
9. File the separate Bug for the missing `refactor` type in
   `scripts/osp_board.py` TYPES.
10. Rebuild the plugin only after the parallel workflow sessions land.

## Tabletop walkthrough (2026-12-06)

A synthetic empty repository `K900` was walked through the route as a
desk-check:

1. Intake: `.osp/` exists, no runnable code, and no `docs/sad/`, so the three
   entry checks pass; type `mvp`, T-large, four-gate budget. A variant with a
   `.py` file is refused and routed to Feature; a variant with an accepted
   `docs/sad/index.md` is refused and routed to Feature or Bug.
2. G1: problem definition produces the PRD `business.md` and the parent Spec
   framing; the grill is recorded in one framing ticket.
3. G2: the in/out list, success metric, and demo path are recorded; the MVP is
   one CLI path, one foundation, and two vertical slices.
4. Greenfield recon: the receipt says `product_code: none`, lists the toolchain
   and one reference implementation, and records two explicit unknowns.
5. Design: the blank-slate module map, `docs/CONTEXT.md`, the SAD twelve
   sections at `0.1.0`, the change TRD, and the MVP baseline ADR are produced;
   the decision log is seeded.
6. Design review: `osp-doc-review` finds no Blocker or High.
7. G3: the client approves the stack and storage; the ADR plain-language
   summary is the decision artifact.
8. Decomposition: one foundation child plus two vertical slices (three total,
   under the six cap); the foundation contract includes the smoke test, the
   root `VERSION`, and the README quickstart.
9. Child delivery: the foundation runs first on the parent branch; each slice is
   a Feature T-small or T-medium; the verify command stays green.
10. Propagation and post-review: the SAD views, PRD, TRD, ADR links, and docs
    index are current; no open Blocker or High.
11. G4: the evidence table, full suite, clean-environment quickstart, SAD/PRD
    check, and the client demo pass; one merge.

The walkthrough confirmed the entry checks, the four gates, the foundation
ordering, the six-child cap, and the clean-environment acceptance. It is a
desk-check, not a live product pilot.

## Evidence (2026-12-06)

- `python -m pytest -q` -> `257 passed in 168.73s`.
- `python scripts/osp_docs_index.py rebuild` / `check` -> `index: OK (150
  entries)`.
- `python scripts/osp_sad_check.py` -> `sad: OK (14 files, version 0.3.1)`.
- New skill and route: `skills/osp-mvp/SKILL.md`,
  `skills/osp-mvp/routes/mvp-greenfield.md`.
- Modes: `osp-architecture-scan` `greenfield`, `osp-codebase-design`
  blank-slate, `osp-architecture-design` bootstrap, `osp-integrated-acceptance`
  `mvp`; `osp-decompose` carries the MVP foundation exception.
- Scripts: `osp_sad_check.py` reads the root `VERSION` first; `osp_board.py`
  accepts `mvp`; `tests/test_osp_sad_check.py` covers the three version
  sources; `tests/test_osp_board.py` covers the `mvp` type and done gate.
- SAD 01/03/05/06/09/12, PRD `features.md`/`index.md`, and `docs/README.md`
  record seven workflows.
- Discovered defect: `scripts/osp_board.py` still omits `refactor` from
  `TYPES`; filed as K72 with
  `docs/specs/2026-12-06-refactor-board-type.md`.
- The tabletop is recorded above.

## Acceptance criteria

- [x] `skills/osp-mvp/SKILL.md` and `routes/mvp-greenfield.md` exist and match
      the sixteen-stage table, the four gates, and the boundaries in this Spec.
- [x] `osp-triage` records the `mvp` type, its routing row, the four-touch
      budget row, and the three entry checks; a failing entry check refuses
      `mvp` and names the correct route.
- [x] `osp-workflow`, `osp-help`, `docs/README.md`, SAD 01/03/05/06/09/12, and
      PRD `features.md` say seven workflows consistently; the tests no longer
      assert six.
- [x] `osp-architecture-scan` (`greenfield`), `osp-codebase-design`
      (blank-slate), `osp-architecture-design` (bootstrap), and
      `osp-integrated-acceptance` (`mvp`) document their modes and contracts.
- [x] The SAD bootstrap produces twelve sections, `index.md`, and
      `views/data-and-state.md` at `0.1.0`; every section marks known /
      assumed / unknown; `09` is seeded with the MVP ADR.
- [x] `osp_sad_check.py` reads the root `VERSION` first, then
      `scripts/version.py`, then the shipped version; a test covers all three
      orders.
- [x] `osp_board.py` accepts `--type mvp`; the parent/child done gate blocks a
      parent with unfinished children.
- [x] `osp-decompose`-driven decomposition yields exactly one foundation child
      plus two to five slices, six at most, and the foundation contract in
      this Spec is checkable.
- [x] The MVP done definition is stated in the route and the parent Spec; the
      client-demo requirement is explicit.
- [x] New route/board/version tests pass; the full suite, docs index check,
      and SAD check are green.
- [x] A tabletop on a synthetic empty repository is recorded in this Spec.
- [x] No new document type, server, database, console, terminal CLI, worktree,
      or PR path is introduced; the six existing routes are behaviourally
      unchanged.

## Write-back check

- [x] The ADR `2026-12-06-mvp-as-seventh-workflow.md` moves from `proposed` to
      `accepted` before implementation starts.
- [x] The SAD views 01/03/05/06/09/12 and the decision log are updated with the
      seventh type and the MVP lifecycle.
- [x] The PRD `features.md` and `docs/README.md` describe the seventh workflow.
- [x] The docs index is rebuilt and checked.
- [x] `osp_sad_check.py` passes with the project version pair.
- [x] The separate `refactor` TYPES Bug is filed.
