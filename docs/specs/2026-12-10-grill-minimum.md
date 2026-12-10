---
id: spec-2026-12-10-grill-minimum
type: spec
work_item: K97
status: satisfied
supersedes: null
owner: pm
created: 2026-12-10
size: T-medium
traces_to: spec-2026-12-02-problem-definition-stage-design (grill decisions)
---

# Spec: Grill Minimum Rounds and Frontier Census

## Background

PM is observed to skip the framing grill or run too few rounds. Three causes
stack:

- The T-small route says "PM and architect are skipped", so the compressed
  framing has no PM and no grill.
- The PM role says "one batched `osp-grill` round", read as "at most one"; every
  tier says "up to 3/5/10" with no floor.
- The stop condition delegates to the problem-definition done checklist, which
  only asks for "client confirmation of the problem statement" and does not
  require a recorded round or an examined frontier. The prior decision — a
  client request to skip the grill keeps the stage `blocked` — is missing from
  the current grill skill.

## Decision

1. **Minimum one round.** Every client-framed delivery item runs at least one
   `osp-grill` round. One round is the floor, not the target; repeat until the
   frontier census closes.
2. **No client-skip waiver.** A client request to skip is recorded as a risk
   and the stage stays `blocked` until a round is presented and confirmed
   (restores the 2026-12-02 rule).
3. **Frontier census.** `problem-definition.md` carries the eight Socratic
   categories; each row is `evidence (file:line)`, `client (D<n>)`, or
   `not applicable (reason)`. A blank, `assumed`, or `unknown` row is an open
   question and forces another round when it passes the three filters.
4. **First-round content.** The first round confirms the problem statement,
   non-goals, acceptance signal, and the riskiest assumption, merged into at
   most three questions; no padding. A detailed request is evidence, not a
   substitute for client confirmation.
5. **Mandatory re-rounds.** A new round opens when an answer changes
   scope/acceptance, a new blocking frontier appears, the draft/Spec introduces
   an unconfirmed behavior, a file fact contradicts the client, or `Other`
   changes a load-bearing assumption.
6. **Stop gate.** Stop only when at least one round is recorded, the census is
   closed, the client confirmed the problem statement in a recorded answer, and
   no blocking open question remains. The cap is a ceiling; a cap with an open
   frontier is `blocked`, never done.
7. **Framing evidence.** The Spec's framing section references the confirming
   `D<n>` and the closed census. A Spec without that evidence is blocked.
8. **Inheritance exemption.** A child item that inherits a confirmed parent
   framing records the parent `D<n>` and may skip a new round unless it adds a
   scope or acceptance decision. A pure fact lookup is not a delivery item.
9. **T-small is compressed, not absent.** PM runs the compressed path with one
   round of 1–2 questions; the architect may be skipped; "PM skipped" is
   removed.

## Changes

| File | Change |
|---|---|
| `skills/osp-grill/SKILL.md` | Add "Minimum rounds and the no-skip rule", "Frontier census", "Mandatory new rounds"; rewrite the stop section as a concrete gate; add the framing-evidence contract. |
| `skills/osp-problem-definition/SKILL.md` | Step 3: at least one round, repeat until the census closes. T-small: at least one compressed round. Method table: "At least 1; up to 3/5/10". Done checklist: a recorded round or a recorded inheritance. Failure rules: client skip → risk + `blocked`. |
| `roles/pm/SKILL.md` | Framing duty: at least one round, repeat until the census closes; do not treat a detailed request as a substitute. Checklist updated. |
| `skills/osp-feature/routes/feature-agile.md` | T-small: remove "PM and architect are skipped"; PM runs one compressed round, the architect may be skipped. T-medium: at least one round, repeat until the census closes. Checklists updated. |
| `skills/osp-feature/routes/feature-architecture.md` | T-large: at least one round and a closed census before the parent Spec; checklist updated. |
| `skills/osp-workflow/SKILL.md` | Stage 2: a recorded grill round (or the inherited parent framing) is the framing evidence; no Spec without it. |

## Acceptance criteria

- [x] `osp-grill` states the one-round floor, the no-skip rule, the census, and the mandatory re-round triggers.
- [x] The stop gate requires a recorded round, a closed census, and a client-confirmed problem statement.
- [x] PM's role and both Feature routes require the round(s) and the census; T-small no longer says PM is skipped.
- [x] `osp-problem-definition` aligns: step 3, T-small, the method table, the done checklist, and the client-skip failure rule.
- [x] A Spec without a confirming `D<n>` (or a recorded parent inheritance) is blocked.
- [x] The inheritance exemption is recorded; a pure fact lookup is excluded.
- [x] The full suite passes and the docs index is rebuilt.

## Test plan

- `Grep` for "PM and architect are skipped", "one batched", and "up to 3/5/10" without a floor; every live hit is changed.
- `Grep` for `Minimum one round`, `Frontier census`, and `D<n>`.
- `uv run pytest -q`.
- `python scripts/osp_docs_index.py rebuild` and `check`.
- `python scripts/osp_sad_check.py`.

## Evidence

- Live surfaces updated: `osp-grill`, `osp-problem-definition`, PM role and
  menu, both Feature routes, and the workflow core. The historical ADR
  `2026-12-02-feature-route-structure` and the prior problem-definition Spec
  carry dated amendment notes.
- Grep for the old phrases finds only historical Specs/records and unrelated
  handoff-budget wording.
- Full suite: 395 passed, 2 skipped.
- Docs index: 199 entries, OK.
- `osp_sad_check.py`: 15 files, version 0.3.9, OK.

## Out of scope

- New scripts or automated transcript checks.
- Changing the Socratic categories or the tier caps.
- Architecture/Algorithm decision-round mechanics beyond the shared grill rule.
