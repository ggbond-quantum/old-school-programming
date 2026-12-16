# OSP Roundtable Trigger Contract

Shared contract for **when** to convene a multi-role roundtable; route files
reference it at their trigger points. `osp-party-mode` owns **how** the room
runs; like `teaching.md`, this file owns no gate of its own.

## Enforcement tier

**Suggestion (must-propose).** On a matching trigger, the route lead (PM for
delivery items) **must propose** a roundtable with the suggested cast;
the user decides. A roundtable is:

- **never a gate** — no work item blocks because a roundtable did not happen;
- **never an attention ticket** — the room is attention the user chooses to
  spend, not scheduled human attention;
- **never a writer** — it never writes ADR/TRD/Spec/board directly; see
  "Write-back" below.

## Trigger scenarios

| # | Scenario | Where it fires | Suggested cast | Exclusions |
|---|---|---|---|---|
| 1 | **Requirement or scope conflict** — two goals, constraints, or stakeholders pull the framing in opposite directions | Feature framing / problem definition (`osp-feature` routes, `osp-problem-definition`) | `pm`, `architect` | Simple ambiguity one grill round resolves |
| 2 | **T-large option comparison** — two or more viable designs must be weighed before the target design is fixed | T-large Feature/Bug target-design stage (`feature-refactor.md`, `bug-refactor.md`) | `architect`, `engineer` | One dominant option, no real runner-up; record why in the checkpoint note |

Deliberate non-triggers:

- **Review pre-flight**: a finished change is examined by the review flow
  (`osp-code-review`, reviewer evidence gate), not a debate room.
- **Non-deterministic bug cause debates**: competing root-cause hypotheses
  become Experiment children (`blocked_by` the parent Bug), where the
  instrument settles the argument with data.

The room uses two to four existing role ids; casting, modes, moderation:
`osp-party-mode`.

## Evidence discipline (owned here, applied by the room)

1. **In-round**: every key claim carries evidence — `file:line`, data, or a
   cited precedent — or is explicitly marked as *opinion*.
2. **At close**: only evidence-backed decisions enter the closing table. A
   belief that survived argument without evidence degrades to the unresolved
   list, never to a decision.

## Write-back

The room closes with a moderator summary; nothing is written unasked. With
user approval:

1. **Minutes** — the session may be recorded at
   `docs/meetings/<date>-<slug>.md` (`templates/process/minutes.md`), approved
   by the user, then committed.
2. **Decisions reach an ADR only by handoff** — the route lead hands off
   (message + minutes path + checklist) to the owning writer skill, e.g.
   `osp-architecture-design`. If the ADR does not exist yet, the conclusions
   become plain-language brief material (style: `teaching.md`). The
   roundtable never writes the ADR itself.

Style for anything the client reads follows `teaching.md`.