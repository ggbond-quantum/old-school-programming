---
name: osp-receive-review
description: '[Testing & quality] Respond to review findings with evidence: restate each finding, verify it, fix or refute it, and re-request review. Not for performing the review or editing the review record.'
---

# OSP Receive Review

Respond to review findings with evidence: restate each finding, verify it, fix or refute it, and re-request review.

## Trigger

- A review verdict with findings arrives for work you produced.
- Not for performing the review, accepting your own work, or editing the reviewer's record.

## Procedure

Review feedback is a technical claim, not an order. Verify before implementing; ask before assuming; technical correctness over social comfort. The reviewer does not edit code; the producer owns the fix. In a delivery item the PM runs this protocol; the reviewer never runs it.

1. **Read** the complete feedback without reacting.
2. **Restate** the requirement in your own words, or ask.
3. **Verify** the claim at the cited `file:line`, reading enough surrounding code to confirm or refute it.
4. **Evaluate** whether it is technically sound for this codebase, the Spec, and the ADRs.
5. **Respond** with a technical acknowledgment or a reasoned pushback. No performative agreement ("You're absolutely right!", "Great point!").
6. **Implement** one item at a time, with a test for each.

If any item is unclear, stop before implementing anything: items may be related, and partial understanding produces the wrong fix. Ask for clarification first.

Fix Blocker/High first, then simple fixes (typos, imports, small corrections), then complex fixes (refactoring, logic). Test each fix, re-run the affected suite, and confirm no regression. Push back with technical reasoning when the suggestion breaks existing behavior or a public contract, the reviewer lacks full context, it violates YAGNI, it is technically wrong for this stack, or it conflicts with an accepted ADR or the client's prior decision. Use specific questions, working tests, and code references. If you were wrong, state the correction factually and move on. Buckets follow `osp-code-review`: **decision-needed** → the client decides; **patch** → the smallest correct fix; **defer** → pre-existing or out-of-scope, recorded on the board or the Spec's deferred list; **rejected** → record the technical reason; never silently drop a finding.

## Gates

- Shared stage, evidence, review, and commit gates: `../osp-workflow/protocol.md`.
- Specification writeback rules: `../osp-workflow/doc-system.md`.
- Done and evidence: every finding has a response (fixed, deferred, rejected with a reason, or escalated to the client); each fix has a test or observable verification and the reviewer re-checked the fixed items; the worklog and the Spec's `## Review findings` reflect the outcome.

## Stop

- No performative agreement or gratitude; state the fix or the pushback.
- No blind implementation before verification.
- No batch-fixing without testing each item.
- No editing the Spec to make a finding disappear.
- Never self-accept.
