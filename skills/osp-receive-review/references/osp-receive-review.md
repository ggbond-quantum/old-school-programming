---
name: osp-receive-review
description: 'Receive code review findings and respond with technical rigor: verify each finding at its cited location, clarify unclear items, fix one item at a time, and push back with evidence when the reviewer is wrong. Use when a review verdict lands on your change. Not for conducting the review (use osp-code-review) or for deciding a one-way door (the client decides).'
---

# OSP Receive Review

## Overview

Review feedback is a technical claim, not an order. Verify before implementing;
ask before assuming; technical correctness over social comfort. The reviewer does
not edit code; the producer owns the fix. In a delivery item the PM runs this
protocol; the reviewer never runs it.

## Protocol

1. **Read** the complete feedback without reacting.
2. **Restate** the requirement in your own words, or ask.
3. **Verify** the claim at the cited `file:line`, reading enough surrounding
   code to confirm or refute it.
4. **Evaluate** whether it is technically sound for this codebase, the Spec, and
   the ADRs.
5. **Respond** with a technical acknowledgment or a reasoned pushback. No
   performative agreement ("You're absolutely right!", "Great point!").
6. **Implement** one item at a time, with a test for each.

## Unclear items

If any item is unclear, stop before implementing anything. Items may be related;
partial understanding produces the wrong fix. Ask for clarification on the
unclear items first.

## Fix order

1. Blocker / High findings.
2. Simple fixes (typos, imports, small corrections).
3. Complex fixes (refactoring, logic).

Test each fix; re-run the affected suite; confirm no regression.

## Pushback

Push back with technical reasoning when:

- the suggestion breaks existing behavior or a public contract;
- the reviewer lacks full context;
- it violates YAGNI (unused code or speculative surface);
- it is technically wrong for this stack;
- it conflicts with an accepted ADR or the client's prior decision.

Use specific questions, working tests, and code references. If you were wrong,
state the correction factually and move on; no long apology.

## Buckets

- **Decision-needed** → the client decides; present the options and consequences.
- **Patch** → apply the smallest correct fix.
- **Defer** → pre-existing or out-of-scope; record on the board or the Spec's
  deferred list.
- **Rejected** → record the technical reason; never silently drop a finding.

## Boundaries

- No performative agreement or gratitude; state the fix or the pushback.
- No blind implementation before verification.
- No batch-fixing without testing each item.
- No editing the Spec to make a finding disappear.
- No Handoff section; external routing belongs to the role preflight and
  `.osp/capabilities.md`.

## Done and evidence

- Every finding has a response: fixed, deferred, rejected with a reason, or
  escalated to the client.
- Each fix has a test or observable verification.
- The reviewer re-checked the fixed items.
- The worklog and the Spec's `## Review findings` reflect the outcome.
