---
id: adr-2026-12-03-bug-debug-discipline
type: adr
work_item: K53
status: accepted
supersedes: null
owner: am
created: 2026-12-03
---

# ADR: Bug debug discipline — diagnosis loop, evidence, and escalation

- Date: 2026-12-03
- Status: accepted

## Context

The Bug route ([2026-12-03-bug-route-structure](2026-12-03-bug-route-structure.md)) requires a recorded failure signature, writes the root cause before GREEN, and sends every Bug through a reviewer evidence check. It does not define **how** the root cause is found: how to build a feedback loop, how to minimise the repro, how to rank and test hypotheses, how to instrument, or how to prove that a regression test actually catches the defect.

Three external references fill that gap:

- `diagnosing-bugs` (mattpocock/skills): build a tight, red-capable feedback loop; reproduce and minimise; rank 3–5 falsifiable hypotheses; instrument one variable at a time; fix at a correct seam; clean up instrumentation.
- `systematic-debugging` (obra/superpowers): no fix without root-cause investigation; check recent changes; trace data flow; one hypothesis at a time; after three failed fixes, question the architecture.
- `verification-before-completion` (obra/superpowers): no completion claim without fresh command output; prove a regression test with a revert-to-red cycle; verify agent reports against the VCS diff.

Two gaps follow. First, the OSP capability table has no debugging domain, so these skills are not discoverable through `.osp/capabilities.md`. Second, the Bug route currently forks an intermittent failure to an Experiment at framing, before trying to raise the reproduction rate, and has no stop rule for repeated failed fixes.

## Decision

1. **Add `skills/osp-debug/SKILL.md` as a supporting discipline skill**, not a sixth workflow. It is mandatory at the Bug RED/diagnose stage and optional when a Feature or Experiment hits a test failure. It defines the OSP phases, evidence, and stop rules; the technique depth stays with the external skills routed through `.osp/capabilities.md`.
2. **Six phases.** (0) Redact secrets and read `docs/CONTEXT.md` plus the relevant ADRs. (1) Build a tight feedback loop: red-capable, deterministic, fast, agent-runnable; raise a non-deterministic reproduction rate before anything else. (2) Reproduce and minimise to the smallest still-red scenario. (3) Rank 3–5 falsifiable hypotheses with predictions; show them to the client once, non-blocking. (4) Instrument one variable at a time; debugger/REPL over targeted logs; `[DEBUG-xxxx]` tags; performance regressions start with a baseline and a profiler. (5) Fix at the correct seam with a failing test; no correct seam is an architectural finding. (6) Clean up, re-run the original loop, and run the revert-to-red regression cycle.
3. **Add a `diagnose` stage to the Bug lifecycle** between RED and fix: `intake → framing → RED → diagnose → fix → GREEN → review → accept → writeback → close`. T-small compresses diagnose into RED/fix. T-large runs diagnose before impact analysis.
4. **Add `## Diagnosis` to the Bug Spec**: feedback-loop command, minimised repro, ranked hypotheses, chosen hypothesis and prediction, instrumentation evidence, fix attempts, escalation. T-small records the compressed version in `.osp/plan.md` and the worklog.
5. **Make verification-before-completion a shared rule** in `osp-workflow/protocol.md`: a completion claim requires fresh command output in the current evidence; the reviewer re-checks the command, exit code, and failure count; agent reports are checked against the VCS diff; a Bug regression test must be proven by reverting the fix and watching it fail, then restoring it and watching it pass.
6. **Add a `debugging` capability domain** to `scripts/osp_capabilities.py`: `diagnosing-bugs`, `systematic-debugging`, `verification-before-completion`, `debugger`, `debug-`, `profiler`; the domain count becomes 13. Missing capabilities fall back to tests, logs, and bisect, and the gap is reported.
7. **Revise the non-deterministic rule.** A Bug first tries to raise its reproduction rate to a debuggable level. If a tight loop can be built, it stays a Bug. Only when the rate cannot be raised does it create an Experiment child (`parent=K<bug>`, `blocked_by=K<bug>`).
8. **Stop after three failed fixes.** Record `Fix attempts` in the Diagnosis section and the worklog. On the third failure, stop: re-grade T-large when the fix is a local cross-module change, or create an Architecture child (`parent=K<bug>`, `blocked_by` the diagnosis record) when a binding design decision is needed. No fix #4 without the decision.
9. **No correct seam.** Record the architectural finding and let the AM re-grade by blast radius; never fabricate a shallow regression test that cannot catch the bug.
10. **Redaction.** Every command, output, and captured artifact is redacted (`<REDACTED>`) before it enters the Spec, worklog, or commit; quote only the lines that carry the signal.

## Alternatives considered

- **Put debugging in `osp-bug/references/`** — rejected: test failures outside a Bug work item would have no skill to load.
- **Copy the external technique details into OSP** — rejected: duplicates mature skills, drifts, and violates the "do not re-implement existing tools" lesson.
- **Put verification only in the reviewer checklist** — rejected: the producing role must verify before claiming; the reviewer checks the claim, not the first verification.
- **Fork every intermittent Bug to an Experiment immediately** — rejected: most intermittent failures are debuggable once the reproduction rate is raised.
- **Re-grade every three-failure case to T-large** — rejected: not every failure is architectural; the decision splits a local cross-module fix from a binding design decision.

## Consequences

- Positive: root-cause work becomes auditable evidence; "tests pass" claims become falsifiable; external debug skills are discoverable through capability routing; repeated failed fixes have an explicit stop.
- Negative / costs: a new skill and a new lifecycle stage; longer Bug Specs; the three-attempt stop is a process gate, not a machine block; the capability domain needs test and generated-table synchronization.
- Follow-ups: implement `osp-debug`; update both Bug routes, triage, protocol, the Bug Spec template, the capability script, tests, `osp-help`, `docs/README.md`, and TRD 01/02/05; no plugin rebuild. A seeded failing test provides the tabletop acceptance evidence.

## Refs

- Five-workflow split: [2026-12-03-five-workflow-split.md](2026-12-03-five-workflow-split.md)
- Bug route structure: [2026-12-03-bug-route-structure.md](2026-12-03-bug-route-structure.md)
- Bug lifecycle: [02-lifecycle-and-gates.md](../trd/2026-12-02-super-agent-workflow/02-lifecycle-and-gates.md)
- External references: `mattpocock/skills` (diagnosing-bugs), `obra/superpowers` (systematic-debugging, verification-before-completion)
