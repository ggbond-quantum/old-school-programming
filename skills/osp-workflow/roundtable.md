# OSP Roundtable Trigger Contract

Shared contract for **when** to convene a multi-role roundtable. The route
files reference this page at their trigger points; `osp-party-mode` owns
**how** the room runs. Like `teaching.md`, this file owns no gate of its own.

## Enforcement tier

**Suggestion (must-propose).** When a trigger below matches, the route lead
(the PM worker lead for a delivery item, the decision lead for an
architecture/algorithm item) **must propose** convening a roundtable to the
user, with the suggested cast; the user decides whether to convene. A
roundtable is:

- **never a gate** — no work item blocks because a roundtable did not happen;
- **never an attention ticket** — the room is attention the user chooses to
  spend, not scheduled human attention;
- **never a writer** — it never writes ADR/TRD/Spec/board directly; see
  "Write-back" below.

## Trigger scenarios

| # | Scenario | Where it fires | Suggested cast | Exclusions |
|---|---|---|---|---|
| 1 | **Requirement or scope conflict** — two goals, constraints, or stakeholders pull the framing in opposite directions | Feature framing / problem definition (`osp-feature` routes, `osp-problem-definition`) | `pm`, `b-analyst` | Simple ambiguity one grill round resolves; use the grill instead |
| 2 | **T-large option comparison** — two or more viable designs must be weighed before the ADR draft | Architecture design stage, option checkpoint (`osp-architecture` stage 5; `osp-feature` architecture lane) | `architect`, `dev`, `engineer` | One dominant option with no real runner-up; record why in the checkpoint note instead |
| 3 | **One-way-door stress test** — an irreversible decision is about to reach the client | Before the one-way-door ticket opens (`osp-architecture` stage 7; `osp-algorithm` Metric gate) | `architect`, `engineer`, `reviewer` | Two-way reversible decisions — the evidence-gate compression already covers them |

Two more cases deliberately do **not** trigger a roundtable:

- **Review pre-flight**: a finished change is examined by the review flow
  (`osp-code-review`, reviewer evidence gate), not a debate room.
- **Non-deterministic bug cause debates**: competing root-cause hypotheses
  become Experiment children (`blocked_by` the parent Bug), where the
  instrument settles the argument with data.

The room asks for two to four existing role ids; casting rules, modes, and
moderation are owned by `osp-party-mode`.

## Evidence discipline (owned here, applied by the room)

1. **In-round**: every key claim carries evidence — `file:line`, data, or a
   cited precedent — or is explicitly marked as *opinion*. Persona voice and
   evidence discipline are independent; a persona may hold an opinion, but the
   room must be able to tell it apart from a fact.
2. **At close**: only evidence-backed decisions enter the closing table. A
   belief that survived argument without evidence degrades to the unresolved
   list, never to a decision.

## Write-back

The room closes with a moderator summary; nothing is written unasked. With
user approval:

1. **Minutes** — the session may be recorded at
   `docs/meetings/<date>-<slug>.md` (`templates/process/minutes.md`), approved by the
   user, then committed.
2. **Decisions reach an ADR only by handoff** — the route lead hands off (message +
   minutes path + checklist) to the owning writer skill, e.g.
   `osp-architecture-design`. If the target ADR does not exist yet, the
   conclusions serve as plain-language brief material (style rules:
   `teaching.md`) and are referenced when the ADR is created in the normal
   decision flow. The roundtable never writes the ADR itself.

Style for anything the client reads follows `teaching.md`.
