---
id: spec-2026-12-03-bug-debug-discipline-implementation
type: spec
work_item: K54
status: draft
supersedes: null
owner: r-analyst
created: 2026-12-03
---

# Spec: Bug debug discipline implementation

- Date: 2026-12-03
- Status: draft
- traces_to: ADR [Bug debug discipline](../adr/2026-12-03-bug-debug-discipline.md); ADR [Bug route structure](../adr/2026-12-03-bug-route-structure.md); ADR [Five workflow split](../adr/2026-12-03-five-workflow-split.md); TRD [01](../trd/2026-12-02-super-agent-workflow/01-object-model.md) / [02](../trd/2026-12-02-super-agent-workflow/02-lifecycle-and-gates.md) / [05](../trd/2026-12-02-super-agent-workflow/05-state-layout-and-file-contracts.md)
- Tech refs: `skills/osp-debug/`, `skills/osp-bug/`, `skills/osp-triage/`, `skills/osp-workflow/protocol.md`, `templates/bug-spec.md`, `scripts/osp_capabilities.py`, `tests/`

## Background

The Bug route has a repro precondition, a root cause before GREEN, and a reviewer evidence check. It does not define how the root cause is found. This Spec implements the accepted debug discipline: a supporting `osp-debug` skill with a tight-loop diagnosis method, an explicit `diagnose` stage in both Bug lanes, a `## Diagnosis` section in the Bug Spec, verification-before-completion in the shared protocol, a `debugging` capability domain, a revised non-deterministic rule, and a three-failure escalation. It must not fork the Bug workflow, duplicate the external debug skills, or change the commit/review evidence gates.

## Scope

**In scope**

- Add `skills/osp-debug/SKILL.md` (six phases, three stop rules, capability routing, redaction, evidence, boundaries).
- Update `skills/osp-bug/SKILL.md` and both Bug routes with the `diagnose` stage and the `osp-debug` reference.
- Update `skills/osp-triage/triage.md` and `SKILL.md` for the revised non-deterministic condition and the three-failure escalation.
- Update `skills/osp-workflow/protocol.md` with verification-before-completion and the Bug diagnosis evidence/done/handoff rules.
- Update `templates/bug-spec.md` with `## Diagnosis` and the new word budget.
- Add the `debugging` capability domain and update the routing tests (12 → 13 domains).
- Update `skills/osp-help/SKILL.md`, `docs/README.md`, and TRD 01/02/05.
- A seeded dry run: a throwaway failing test walked through the six phases and the three-failure escalation.

**Out of scope**

- Plugin rebuild (deferred per the five-workflow ADR).
- Detailed Experiment and Architecture routes.
- Feature route changes beyond the optional `osp-debug` reference in its skill description.
- Hook, commit-gate, or evidence-gate behavior changes.
- Any server, database, console, or terminal CLI.

## Contracts

### `skills/osp-debug/SKILL.md`

- Front-matter description includes "Not for" (the domain-skill test requires it) and the trigger "diagnose/debug this"; it is a supporting skill, not a sixth workflow.
- Sections: Overview; When to use; Capability routing; Phase 0 (redact and context); Phase 1 (tight feedback loop); Phase 2 (reproduce and minimise); Phase 3 (ranked hypotheses); Phase 4 (instrument); Phase 5 (fix and regression); Phase 6 (cleanup and verify); Stop rules; Evidence; Boundaries.
- Phase 1 criteria: red-capable, deterministic, fast, agent-runnable; the loop types are failing test, CLI fixture diff, trace replay, minimal harness, property/fuzz loop, bisection, differential; a non-deterministic failure raises its reproduction rate first.
- Phase 3: 3–5 ranked falsifiable hypotheses, each with a prediction; the client sees the list once, non-blocking.
- Phase 4: one variable at a time; debugger/REPL first, targeted logs second; `[DEBUG-xxxx]` tags; performance regressions start with a baseline and a profiler.
- Phase 5: failing test at the correct seam; no correct seam is an architectural finding; root cause before GREEN.
- Phase 6: re-run the original loop; regression revert-to-red cycle (write → pass → revert fix → must fail → restore → pass); delete every `[DEBUG-]`; state the correct hypothesis in the commit message.
- Stop rules: no loop → stop and ask for an environment, an artifact, or instrumentation permission; three failed fixes → stop and escalate; no seam → record the finding.
- Capability routing: read `.osp/capabilities.md`; prefer the `debugging` domain's external skills; the six phases are the fallback; record Required/Optional in `.osp/plan.md`.
- Redaction: secrets become `<REDACTED>`; quote only the signal lines.
- Boundaries: no production feature work; no experiment design; no Bug route bypass; no long-running services; no credentials in evidence.
- Keep the skill under 130 lines.

### Bug entry and routes

- `osp-bug/SKILL.md`: the contract says "Diagnosis: load `osp-debug` at RED/diagnose; T-small records a compressed diagnosis; T-medium/T-large write `## Diagnosis`." The acceptance section includes the diagnosis record and the revert cycle.
- `routes/bug-agile.md`:
  - T-small table: row 2 becomes "RED + diagnose (compressed)" with `.osp/plan.md` (loop command, one hypothesis, root cause), gate RED; the rest of the table is unchanged.
  - T-medium table: insert `diagnose` between RED and fix (engineer, `## Diagnosis`, commit gate, no human); renumber the remaining rows.
  - Rules add: 3–5 hypotheses for T-medium; one variable per probe; remove `[DEBUG-]`; revert red-green check; three-failure escalation; intermittent failures attempt a higher reproduction rate before an Experiment child.
- `routes/bug-architecture.md`:
  - Insert `diagnose` after framing and before impact analysis (engineer/architect, diagnosis record, commit gate); a hypothesis that points at an architecture cause continues into the existing lane; renumber the table.
  - Rules add the three-failure escalation: re-grade T-large for a local cross-module fix, or create an Architecture child (`parent=K<bug>`, `blocked_by` the diagnosis record).
  - The parent and child section notes the Architecture child handoff.

### Triage

- `skills/osp-triage/triage.md`: the classification and regression notes are unchanged; add the non-deterministic rule and the three-failure escalation to the Bug rubric section.
- `skills/osp-triage/SKILL.md`: the condition "non-deterministic Bug creates an Experiment child" becomes "first try to raise the reproduction rate with `osp-debug`; create the Experiment child only when the rate cannot be raised." The three-failure escalation is recorded by the Bug route, not as a new type. No budget change.

### Shared protocol

- Add **Verification before completion** after the Bug review matrix:
  - No completion claim without fresh command output in the current evidence.
  - The reviewer re-checks the command, exit code, and failure count; agent reports are checked against the VCS diff.
  - A Bug regression test is proven by the revert-to-red cycle; a passing run alone is not sufficient.
  - Stale, partial, or extrapolated evidence does not count.
- Bug review matrix evidence check adds: diagnosis record exists, hypotheses are falsifiable, instrumentation is removed, the revert cycle is recorded.
- Bug document tiers: T-small `.osp/plan.md` includes the compressed diagnosis; T-medium/T-large Specs include `## Diagnosis`.
- Handoffs: add the Bug → Architecture three-failure escalation.
- Bug done gate: add the diagnosis record and the revert cycle.
- Non-deterministic handoff wording updated to the rate-raising rule.

### Bug Spec template

- Add `## Diagnosis` between `## Reproduction (RED)` and `## Root cause` with: Feedback loop; Minimised repro; Hypotheses (ranked, falsifiable); Chosen hypothesis and prediction; Instrumentation; Fix attempts; Escalation.
- Word budget: aim ≤800 words, excluding captured command output.
- T-small does not use this template; `.osp/plan.md` records the compressed diagnosis.

### Capability domain

- `scripts/osp_capabilities.py`: add `"debugging"` with primary patterns `diagnosing-bugs`, `systematic-debugging`, `verification-before-completion`, `debugger`, `debug-`, `profiler`; handoff text and missing message.
- `tests/test_osp_routing.py`: domain count 12 → 13; add `osp-debug` to `DOMAIN_SKILLS`.
- `tests/test_osp_debug_skill.py`: front-matter, six phases, stop rules, capability routing, redaction, no Handoff section; Bug entry/routes reference `osp-debug`; template has `## Diagnosis`; protocol has the verification section.

### Docs and TRD

- `skills/osp-help/SKILL.md`: add an `osp-debug` row.
- `docs/README.md`: add `osp-debug` and the `debugging` domain to the skills/capability paragraph.
- TRD 01: the `stage` enum notes that Bug adds `diagnose` between RED and fix.
- TRD 02: the Bug lifecycle row adds `diagnose`; a note says T-small compresses it and T-large runs it before impact analysis; the acceptance matrix Bug row adds the diagnosis record.
- TRD 05: the Bug Spec note adds the `## Diagnosis` section.

## Work breakdown

| # | Work | Concrete changes |
|---|---|---|
| 1 | Debug skill | `skills/osp-debug/SKILL.md`: six phases, stop rules, capability routing, redaction, evidence |
| 2 | Bug entry and lanes | `osp-bug/SKILL.md`, `bug-agile.md`, `bug-architecture.md`: diagnose stage, `osp-debug` reference, escalation |
| 3 | Triage | `osp-triage/triage.md`, `SKILL.md`: rate-raising rule, three-failure escalation |
| 4 | Protocol | `osp-workflow/protocol.md`: verification-before-completion, diagnosis evidence, done gate, handoff |
| 5 | Template | `templates/bug-spec.md`: `## Diagnosis`, word budget |
| 6 | Capability domain | `scripts/osp_capabilities.py`, `tests/test_osp_routing.py`, `tests/test_osp_debug_skill.py` |
| 7 | Docs and TRD | `osp-help`, `docs/README.md`, TRD 01/02/05 |
| 8 | Dry run | Seeded failing test through the six phases and the three-failure escalation |

## Acceptance criteria

- [ ] `skills/osp-debug/SKILL.md` exists with valid front-matter, the six phases, the three stop rules, capability routing, redaction, evidence, and boundaries; no `## Handoff` section; under 130 lines.
- [ ] `skills/osp-bug/SKILL.md` loads `osp-debug` at RED/diagnose, names the diagnosis evidence, and keeps the T-small compression explicit.
- [ ] `bug-agile.md` shows the compressed T-small diagnosis and a separate T-medium diagnose stage; its rules include hypotheses, instrumentation cleanup, the revert cycle, the rate-raising rule, and the three-failure escalation.
- [ ] `bug-architecture.md` shows the diagnose stage before impact analysis and the Architecture-child escalation; the table is renumbered.
- [ ] `osp-triage/triage.md` and `SKILL.md` carry the revised non-deterministic rule and the three-failure escalation.
- [ ] `osp-workflow/protocol.md` carries the verification-before-completion section, the diagnosis evidence in the Bug review matrix, the done gate, and the Bug → Architecture handoff.
- [ ] `templates/bug-spec.md` has `## Diagnosis` with all fields between Reproduction and Root cause; the word budget is 800.
- [ ] `scripts/osp_capabilities.py` has the `debugging` domain; `tests/test_osp_routing.py` expects 13 domains and `osp-debug` in the domain-skill check; `tests/test_osp_debug_skill.py` passes.
- [ ] `osp-help` and `docs/README.md` list `osp-debug` and the debugging domain; TRD 01/02/05 carry the diagnose-stage and diagnosis-section amendments.
- [ ] `uv run pytest -q` is green; the docs index rebuilt twice is byte-identical; the plugin is not rebuilt.
- [ ] A seeded dry run is recorded: a temporary failing test exercised phases 1–6, the revert cycle, and the three-failure escalation tabletop; no fixture is left behind.
- [ ] OBSERVING and the hook/commit/evidence gates are unchanged.

## Test plan

- `tests/test_osp_debug_skill.py`: file/front-matter; phase headings; stop rules; capability routing and redaction; no Handoff section; Bug entry/routes reference; template `## Diagnosis`; protocol verification section.
- `tests/test_osp_routing.py`: 13 domains; `osp-debug` in `DOMAIN_SKILLS`.
- Existing `tests/test_osp_bug_route.py`: add the `## Diagnosis` heading to the template check; assert the diagnose stage references.
- Reference scan: no stale `osp-workflow/routes/bug-`; no interface-only wording.
- Docs: `python scripts/osp_docs_index.py rebuild` twice, compare byte-for-byte.
- Full run: `uv run pytest -q`.

## Dry run

- Create a throwaway failing test in a temporary directory (no production change); run the six phases: loop, minimise, 3 hypotheses, one instrumentation probe, fix, revert-to-red cycle, cleanup.
- Record the loop command, the minimised repro, the ranked hypotheses, the chosen prediction, the instrumentation output, the revert result, and `Fix attempts`.
- Tabletop the three-failure escalation: on the third failed fix, re-grade T-large for a local cross-module change or open an Architecture child for a binding design decision.
- Delete the temporary fixture; the evidence goes into this Spec's evidence section.

## Evidence

_(to be filled during implementation)_

## Write-back check

- [ ] New architectural decision made? → ADR [2026-12-03-bug-debug-discipline](../adr/2026-12-03-bug-debug-discipline.md) accepted.
- [ ] Conventions or architecture changed? → TRD 01/02/05 updated.
- [ ] Project structure changed? → refresh the digest with `python scripts/osp_init.py`.

## Risks

- `triage.md`, `protocol.md`, `docs/README.md`, and `osp-help` are shared with parallel sessions → re-read before each commit; keep diffs additive.
- The domain count 12 → 13 touches the capability test and the generated table → update both and run the routing test.
- The diagnose stage changes both Bug lanes and TRD 02 → keep the T-small compression explicit and renumber the tables carefully.
- The capability patterns can match unintended skills (`debug-` is a prefix) → verify the generated table against the real skill set.
- The three-failure rule is process-enforced, not a hook → record `Fix attempts` in the diagnosis evidence and check it in the reviewer matrix.
- The external skill names can drift → the domain falls back to tests/logs/bisect and reports the gap.

## Commit split

1. `docs(adr): record the Bug debug discipline and escalation` — ADR + five-workflow handoff row + K53 (done: `0527f6f`).
2. `chore(board): close K53 and open K54` — board only (done: `2c7c2da`).
3. `docs(spec): add the Bug debug discipline implementation spec` — this Spec + K54.
4. `feat(debug): add the osp-debug discipline skill` — `skills/osp-debug/SKILL.md`.
5. `feat(bug): add the diagnose stage and reference osp-debug` — `osp-bug/SKILL.md`, both lanes.
6. `feat(triage): revise the non-deterministic and escalation routing` — `osp-triage/triage.md`, `SKILL.md`.
7. `feat(protocol): add verification-before-completion and diagnosis evidence` — `osp-workflow/protocol.md`.
8. `feat(templates): add the Diagnosis section` — `templates/bug-spec.md`.
9. `feat(capabilities): add the debugging domain and update docs/tests` — `osp_capabilities.py`, routing/debug tests, `osp-help`, `docs/README.md`, TRD 01/02/05.

## Migration safety and concurrent work

- Re-read `git status`, the board, and every target file before staging; other sessions may have changed them.
- Do not touch the pre-existing unrelated modifications (`.osp/contract.json`, `docs/trd/2026-10-27-role-management-system/conventions.md`, `roles/architect/SOUL.md`, untracked handoff/plan/spec files).
- Stage exactly the request files; never `git add -A`; never `--no-verify`.
- The plugin rebuild stays a follow-up until the other workflow sessions' WIP lands.
