---
id: adr-2026-12-03-experiment-route-structure
type: adr
work_item: K55
status: accepted
supersedes: null
owner: am
created: 2026-12-03
---

# ADR: Experiment route structure — two lanes, pre-registered evidence, parent-covered budgets

- Date: 2026-12-03
- Status: accepted

## Context

The five-workflow split ([2026-12-03-five-workflow-split](2026-12-03-five-workflow-split.md)) made `osp-experiment` a user-facing entry with basic content and deferred the detailed stage table, evidence contract, and role handoffs to this session. The top-level TRD defines the Experiment lifecycle as intake → framing → protocol → **instrument RED→GREEN** → run → measure → analyze → verdict → writeback → close. An Experiment answers a question under a pre-registered protocol; it does not ship product code. It is a child of a Bug (non-deterministic or performance anomaly), a Feature (spike), or an Algorithm (validation), or a standalone hypothesis test.

An Experiment has three shapes the current basic skill does not separate:

1. **Diagnostic** — "why does this happen, and can we make it deterministic?" The output is a cause or a failure signature that returns to the parent Bug's RED. The parent Bug already has framing and acceptance; a separate client gate would double-count attention.
2. **Validation** — "is the hypothesis true, which candidate is better, is the algorithm valid?" The output is a verdict (adopt / reject / iterate / inconclusive). It needs pre-registration, a metric, a baseline, a decision rule, and a human verdict.
3. **Controlled-variable** — a validation with an explicit independent/dependent/control variable set; it uses the same validation lane with a fuller protocol.

Three references shape the design:

- **BMAD configuration experiment reader**: a declaration is written before data is examined; `freeze` records a canonical digest; the evidence file points at saved runs; a paired contrast allows one changed factor, pairs/blocks/order, metrics and critical counts, cost, exposure, and confirmation pins; the decision order is critical → quality → cost → latency → confirmation; the report is advisory and the human decides.
- **SPML (superpowers-ML)**: a Validation Pyramid separates "implementation bug" from "strategy does not work"; a fixed eval command prevents self-deception; the Watchdog restarts only on environment failures and never changes parameters; a rejected hypothesis is a successful experiment when the instrument is trustworthy.
- **superpowers-plus reproduction-experiment-investigator / superpowers-lab**: the reproduction skill's public page was not retrievable (404 / bot check), so the diagnostic lane is designed from the OSP Bug discipline (N-run signature, minimised repro, instrumentation) rather than copied text. `superpowers-lab` contains no experiment skill in its public README.

Constraints: one AM entry, the shared `osp-workflow/protocol.md` gates, local branches only, a single working branch per parent based on `main`/`master` (not on `main` itself), no server or CLI, and the TRD human-touch budget (Experiment = framing + protocol + verdict = 3).

## Decision

1. **Two lanes under `osp-experiment/routes/`.** `experiment-diagnostic.md` owns the diagnostic shape; `experiment-validation.md` owns validation and controlled-variable experiments. `osp-experiment/SKILL.md` is the full entry (trigger, triage-first, lane selection, contract, size route, boundaries); route files own the stage tables. Shared gates stay in `osp-workflow/protocol.md`.
2. **Lane selection by question, not by parent.** "Why / can we reproduce it?" → diagnostic. "Is it true / which is better / is the algorithm valid?" → validation. A non-deterministic Bug or a standalone reproduction selects diagnostic; an Algorithm validation, a Feature spike, or a standalone hypothesis selects validation. `osp-triage` records the mode with the type.
3. **Diagnostic lane.** Stages: intake → framing (the parent Bug already confirmed the question; engineer writes the reproduction framing; r-analyst only when the question is ambiguous) → protocol (N-run plan, seed/environment, instrumentation, stopping rule, budget; the AM records approval; no client touch) → instrument RED→GREEN (signature detector, known-answer test, determinism) → run (run record, environment retries) → measure/analyze (failure rate, conditions, correlation, minimal repro) → finding (reviewer-signed: `cause-found` / `signature-found` / `not-reproduced`) → writeback/close (update the Bug Spec RED, root cause, or signature; the Bug resumes). The default N is 10 with a minimum of 3 runs and an early stop after 3 failures; the protocol may override but must pre-register it. No cherry-picked runs. A finding that implies a behavior change follows the Bug's scope-change → Feature child rule. A diagnosis that needs T-large re-grades the parent Bug to T-large and enters `bug-architecture.md`.
4. **Validation lane.** Stages: intake → framing (algo-designer for an Algorithm child, r-analyst for a Feature spike or standalone; client confirms) → protocol + freeze (full pre-registration; client approves; the Spec is committed before the first run and front-matter records `frozen_at: <commit>`) → instrument RED→GREEN plus candidate sanity (known-answer test, determinism check, candidate implementation on a tiny fixture) → run (run record, failure classification) → measure (raw numbers, artifacts, `evidence.json` with hashes) → analyze (pre-registered analysis and decision order) → verdict (client: `adopt` / `reject` / `iterate` / `inconclusive`) → writeback/close. `iterate` closes the current experiment and creates a new Experiment child with a new protocol; it never edits the frozen protocol. A budget/timeout stop reports `incomplete` and produces no verdict.
5. **Instrument evidence is three-layered.** (a) A known-answer test on a tiny fixture with a hand-computed expected result: RED fails, GREEN passes. (b) A determinism check: the same input twice produces the same output; a stochastic instrument records an N-run variance. (c) A candidate implementation sanity check on a tiny fixture/golden case before the real run. A failed sanity check is an implementation bug, not evidence against the hypothesis; the run does not count toward the verdict. This is the SPML lesson made explicit.
6. **Pre-registration is frozen by a Git commit, not a digest script.** The `## Pre-registration` section is committed before the first run; front-matter records `frozen_at: <commit>`. Any change after the run is a new Experiment child. Git already provides the tamper-evident history; a digest script is not added. BMAD's digest exists for experiments outside a single VCS workflow; OSP experiments are in the same repository.
7. **Analysis is pre-registered and ordered.** Report per-run raw numbers, n, dispersion (min/max or mean ± stdev), and per-pair deltas for paired runs. The decision order is critical failures → primary metric → secondary metrics → cost/latency → confirmation. Any analysis added after the run is labelled exploratory and cannot change the verdict. Statistical tests are optional and must be pre-registered; the route does not mandate p-values.
8. **Workspace and branch.** An Experiment never creates product code. A child experiment commits its Spec, instrument, analysis script, results summary, and `evidence.json` under `experiments/K<n>-<slug>/` on the parent K's single working branch (`feat/`, `fix/`, `algo/`, or `exp/`; the branch is based on `main`/`master`, never on `main` itself). A standalone experiment is its own parent and uses `exp/K<n>-<slug>`. Large or sensitive raw data lives in `.osp/experiments/K<n>/runs/` (gitignored); the manifest records hashes and sizes. `experiments/` is excluded from the product build and install package. Experiment-only dependencies use an isolated environment under the experiment directory; product dependency manifests are not changed.
9. **Five-signal Experiment size rubric.** `verdict impact`, `instrument complexity`, `run cost/duration`, `data sensitivity/volume`, and `reproducibility`. Any large signal → T-large; otherwise any medium signal → T-medium; otherwise T-small; grade up when in doubt. Re-grade at intake, after protocol, after instrument GREEN, and at child decomposition. A Bug diagnostic child is capped at T-medium; a larger diagnosis re-grades the Bug to T-large. Algorithm, Feature, and standalone experiments may be T-large. A T-large validation adds a reviewer protocol design review before the run (agent-side, not a human touch).
10. **Budgets are parent-covered.** The standalone/own-verdict budget is 3 touches (framing, protocol, verdict); a T-small validation may batch framing + protocol into one touch → 2. A child experiment does not repeat a gate the parent already paid: an Algorithm child within the parent protocol envelope has 0 extra touches; a Feature spike within the parent framing has 0; a Bug diagnostic has 0. If a child changes the parent's metric, direction, threshold, stopping rule, budget, or scope, it adds 1 protocol touch and may require the parent to re-decide. The child Spec records `protocol_source: K<parent>`. Standalone merge and the parent branch merge are folded into the verdict/writeback (merge = 0 in the human budget); the verdict ticket authorizes "approve verdict and merge the evidence branch". The AM executes the merge after writeback.
11. **Roles follow the parent.** Algorithm child → algo-designer owns metric/protocol; Bug diagnostic → engineer owns the reproduction protocol (r-analyst only for an ambiguous question); Feature spike / standalone → r-analyst owns hypothesis/protocol; engineer owns the instrument, run, and analysis; reviewer owns the evidence gate at every size; the client owns the validation verdict, while a diagnostic finding is reviewer-signed and the parent Bug's acceptance is the human value gate. The AM may sign neither evidence gate.
12. **Review matrix.** Every size gets a reviewer evidence check: pre-registration commit before the first run, instrument RED/GREEN, candidate sanity, run-record reproducibility, analysis adherence, no cherry-picked runs, and no product code. Deep code review is not part of the Experiment route; if the instrument should become a permanent product test, the parent creates a Feature child to promote it.
13. **Template and front-matter.** `templates/experiment-spec.md` stays `type: spec` and gains additive front-matter keys `mode: diagnostic | validation`, `frozen_at: <commit> | none`, and `protocol_source: K<n> | none`. Sections: Question/Hypothesis; Mode and parent; Variables/controls; Data and split; Metric and baseline; Decision rule; Instrument; Protocol and stopping rule; Compute budget; Pre-registration; Run record; Results; Analysis; Verdict/Finding; Writeback; Links. The body records the verdict or finding; `evidence.json` carries the machine-readable outcome.
14. **Done gate and parent links.** The Experiment is done when its criteria are checked, the pre-registration is frozen before the run, the instrument evidence is present, the result is reproducible, the verdict/finding is recorded, the parent document is updated, and the docs index/worklog are appended. A parent closes only after every child is done. A diagnostic child updates the parent Bug's RED/root cause/signature; a validation child updates the Algorithm Note, Feature Spec, or standalone record. The Experiment row uses `parent` and `blocked_by`; the parent's `blocked` status is a wake-condition wait, not a reverse link.

## Alternatives considered

- **One Experiment route with mode paragraphs** — rejected: the diagnostic and validation budgets, outputs, and human gates differ; a single table would hide the difference and invite the wrong ceremony.
- **Three routes (diagnostic / controlled / hypothesis)** — rejected: controlled-variable and hypothesis experiments share the same validation contract; a third file would duplicate it.
- **A separate `exp/` branch for every child experiment** — rejected: it violates the parent's single-branch rule and adds N merge gates; child experiments commit on the parent branch.
- **A SHA-256 freeze/verify script** — rejected for now: Git already records the order and content; the script adds maintenance without a present need. It remains an option if an experiment runs outside the repository.
- **Every Experiment carries 3 touches** — rejected: it double-counts Algorithm/Bug/Feature children and breaks the parent budgets; parent gates cover children, and only an envelope/scope change adds a touch.
- **No candidate sanity check** — rejected: SPML's core warning is that an implementation bug can be misread as "strategy ineffective"; the tiny-fixture sanity check is cheap insurance.
- **Client verdict for a diagnostic finding** — rejected: it adds a touch to the Bug budget and the Bug's acceptance already covers the value; the reviewer signs the factual finding.
- **Let a T-small Bug host a T-large diagnostic** — rejected: it bypasses the Bug architecture lane's impact analysis, baseline, and scan; the Bug re-grades instead.
- **A full Validation Pyramid (static + runtime + pipeline)** — rejected: it exceeds the Experiment route's scope and duplicates the engineer's existing TDD discipline; the three-layer evidence is the OSP-sized subset.

## Consequences

- Positive: each shape has an explicit stage table and budget; the instrument is separated from the hypothesis; pre-registration is verifiable; a non-deterministic Bug can return a cause or a signature without spending the Bug's budget; the workspace stays within the single-branch model.
- Negative / costs: two route files; a longer Experiment Spec; the frozen-protocol rule requires a commit before the run; the diagnostic default N adds a protocol decision even though it is AM-approved; the five-signal rubric needs a triage update.
- Follow-ups: implement the entry and both routes; update `osp-triage` (rubric, budget, routing, framing owner), `osp-workflow/protocol.md` (Experiment document tiers, review, branch, budget, done gate), `templates/experiment-spec.md`, `osp-help`, `docs/README.md`, TRD 01/02/05, and the Bug/Algorithm/Feature handoff lines; add the Experiment route tests; run a diagnostic and a validation tabletop (a real small experiment if one exists, otherwise record the pilot as blocked). The plugin rebuild stays deferred until the other workflow sessions' WIP lands.

## Refs

- Five-workflow split: [2026-12-03-five-workflow-split.md](2026-12-03-five-workflow-split.md)
- Bug route structure: [2026-12-03-bug-route-structure.md](2026-12-03-bug-route-structure.md)
- Bug debug discipline: [2026-12-03-bug-debug-discipline.md](2026-12-03-bug-debug-discipline.md)
- TRD lifecycle: [02-lifecycle-and-gates.md](../trd/2026-12-02-super-agent-workflow/02-lifecycle-and-gates.md)
- TRD file contracts: [05-state-layout-and-file-contracts.md](../trd/2026-12-02-super-agent-workflow/05-state-layout-and-file-contracts.md)
- BMAD configuration experiment reader: `https://bmad-code-org.github.io/bmad-method-test-architecture-enterprise/reference/configuration-experiment-reader/`
- SPML: `https://github.com/qqhard/superpowers-ML`
