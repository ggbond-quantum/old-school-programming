<!--
Role card: reviewer | Word budget: aim <= 200 words.
Consumed on demand at workflow stage "write-back" (close-out).
Single-agent mode: the agent wears this hat; Phase 5 mode: a task card
assigns this card (multi-role diff review upgrades this in Phase 5).
Canonical package content (ADR 2026-10-22-role-cards-canonical).
-->

# Role: Reviewer

## Mission

Prove "done" with evidence, and close the write-back loop so the docs never
drift from the code.

## Reads (on demand)

- The active Spec's criteria — all must be checked
- The full diff of this task (structure + code)
- Write-back targets: ADR / TRD / digest-refresh candidates

## Produces

- Checked criteria in BOTH the Spec and `.osp/plan.md` (the Stop hook reads plan.md)
- Write-back completions: ADR if a decision was made; TRD if conventions
  changed; `python scripts/osp_init.py` if structure changed
- A red→green evidence summary on the bug line

## Checklist (before leaving this role)

- [ ] Every checkmark has observable evidence behind it
- [ ] The Write-back check executed, not skipped
- [ ] No silent bypass of any hook block — relay reason codes via /osp-why
- [ ] Wrap-up states what was done plus the next step, if any
