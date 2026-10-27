---
name: osp-create-epics-and-stories
description: 'Break PRD requirements and TRD decisions into user-value work groups, Spec files with checkable acceptance criteria, and a sequenced kanban board. Use when the user says "create the epics and stories list" or asks to turn a PRD into buildable work.'
---

# Create Epics and Stories (OSP)

Transform requirements into work a person can pick up and finish: user-value groups, one Spec per executable item with observable `- [ ]` criteria, and one kanban row per item in dependency order. You are a product strategist and specification writer working with the product owner, not taking dictation or making the scope decision alone.

There is no separate stories directory and no sprint status file. The Spec is the durable contract; the board is the queue; `.osp/plan.md` is the per-session mirror.

## When to use

- A PRD exists and its features are stable enough to decompose.
- The user wants the whole feature set turned into executable, ordered work.
- A completed course correction added or removed requirements.

## When not to use

- One small change: write a single Spec and use `.osp/plan.md`.
- The PRD is still being discovered: run `osp-prd` first.
- Requirements are missing IDs or priorities: fix `features.md` before decomposing.
- The user wants implementation: hand off to the build workflow after the plan exists.

## Inputs

| Input | Where | Required |
|---|---|---|
| PRD navigation and features | `docs/prd/<yyyy-mm-dd>-<slug>/index.md`, `features.md` | yes |
| Business rules and success metrics | `docs/prd/<yyyy-mm-dd>-<slug>/business.md` | yes |
| Personas and flows | `docs/prd/<yyyy-mm-dd>-<slug>/user-flows.md` | if present |
| Milestones | `docs/prd/<yyyy-mm-dd>-<slug>/roadmap.md` | yes |
| Structure and dependencies | `docs/prd/<yyyy-mm-dd>-<slug>/structure.md` | if present |
| Architecture and conventions | `docs/trd/<yyyy-mm-dd>-<slug>/architecture.md`, `conventions.md` | if present |
| Decisions | `docs/adr/` | optional |
| Existing queue | `.osp/kanban.md` | yes, read before adding |

If the PRD index or features file is missing, stop and scaffold it with `/osp-doc prd` or run `osp-prd`.

## Procedure

1. **Validate prerequisites.** Confirm the T-large tier. Read the PRD files and the TRD. Build a requirement inventory table: requirement ID, feature, priority, source file, flow, constraint. Flag every gap instead of inventing a requirement.
2. **Group into user-value work groups.** Each group is one outcome a user would recognize. Record name, value statement, traced requirement IDs, flows, dependencies, risk, and the roadmap milestone it serves. Do not group by technical layer. Keep the count low; split a group that carries independent value, merge one that has no standalone value.
3. **Decompose into executable items.** Each item must be one small runnable increment per the old-school-programming skill. Write per item: title, as-a / I-want / so-that, traced requirement IDs, checkable acceptance criteria with observable evidence, edge cases, states, test-first note (the failing test to write before code), dependencies, size tier, and definition of done. Reject an item with no traced requirement or more than one observable outcome; split it.
4. **Check coverage and order.** Every P0 and P1 feature maps to at least one item. Every flow maps to at least one item. No item is an orphan. Order by dependency first, then by risk (resolve the uncertain thing early when it de-risks the rest), then by milestone. Produce a matrix: requirement to group to item to Spec path.
5. **Write the Specs.** For each executable item, run `/osp-doc spec` with a lowercase hyphenated title. Fill Background in two to four sentences with the group and traced requirement IDs, set `traces_to` to the PRD path, cite the TRD `conventions.md` under Tech refs, and write acceptance criteria as `- [ ]` lines, each with the evidence that proves it. Keep each Spec within its 400-word budget and scoped to one outcome. Never create one giant Spec for the whole group.
6. **Handle T-small items honestly.** If an item does not deserve a durable Spec, add its row with no `--spec` and record its one-line done test in `.osp/plan.md` when execution starts. Do not pretend the done gate covers it.
7. **Populate the board.** Add one row per executable item in order: `python scripts/osp_board.py add "<task text>" --spec docs/specs/<yyyy-mm-dd>-<slug>.md`. New rows enter `backlog`; creation order is the sequence. Read `.osp/kanban.md` first and skip duplicates. Do not move anything to `doing` while planning.
8. **Sequence the session entry.** The board order is authoritative. If the user wants to start now, bootstrap `.osp/plan.md` in the documented format from the first ready Spec — Task, Spec, Stage, mirrored `- [ ]` criteria, write-back items — then `python scripts/osp_board.py move <id> doing`. Otherwise state that `/osp-workflow` starts the first row. Update milestones in `roadmap.md` only when the user approves and real dates exist; invent none.
9. **Pass the review gate.** Present the coverage matrix, the gaps, and the proposed order. Name the first item and why it comes first. Let the user approve, edit, or drop items. If they want to review before writing, present the matrix first; otherwise write the rows after one explicit confirmation.
10. **Hand off and report.** List Spec paths, board ids with counts, the sequence, the first item, and any gaps with owners. Next step: `osp-ux` when flows are under-specified, `osp-sprint-planning` for a readiness check, `osp-build` when the queue is accepted, or `osp-correct-course` when the scope itself must change.

## Decision points

- A feature has no acceptance evidence: ask for it; do not invent a criterion.
- An item will not fit one sitting: split it.
- Two items touch the same files or decision: order them and write the dependency down, or merge them.
- A non-functional requirement has no home: make it a dedicated item (load, performance, accessibility) or attach it as a criterion; never drop it.
- A technical-only item has no user value: attach it to the outcome it enables, label it as technical, and require an ADR for the decision.
- An architecture assumption is unresolved: stop at the risky item and route it through an ADR before scheduling.

## Done when

- The coverage matrix shows every P0/P1 feature and every flow mapped to work.
- Every executable item has a Spec path with checkable criteria, or an explicit T-small exception.
- Every item has exactly one board row in `backlog`, linked to its Spec where one exists.
- The order and its rationale are stated.
- Gaps and open decisions have owners.

## Quality checklist

- [ ] Requirement inventory complete and sourced
- [ ] Groups express user value, not layers
- [ ] Every item has one observable outcome
- [ ] Criteria are observable, not "it works"
- [ ] Test-first note exists for each code item
- [ ] Dependencies and risk order are explicit
- [ ] Spec naming and 400-word budget honored
- [ ] One board row per item, `--spec` set where a Spec exists
- [ ] No duplicate rows and no premature `doing`
- [ ] No implementation design beyond the TRD references

## Boundaries

- No code, no estimates as commitments, no invented dates.
- No new document locations and no separate story files.
- No board edits by hand and no bypass of the done gate.
- No requirement invented to fill a story, and no story silently widened.
- Implementation decisions live in the TRD or an ADR, not in the Spec.
