---
id: spec-2026-12-11-skill-spec-slimming
type: spec
work_item: K104
status: satisfied
supersedes: null
owner: architect
created: 2026-12-11
---

# Refactor Spec: Slim the skill specifications to a five-section surface

- Date: 2026-12-11
- Status: satisfied
- Related ADR(s): [ADR 2026-12-11 skill surface phase consolidation](../adr/2026-12-11-skill-surface-phase-consolidation.md)
- Related change TRD: none — the change moves skill prose and adds budgets/tests.

## Goal and non-goals

**Goal.** Every registered `SKILL.md` becomes a thin five-section entry
(`Trigger`, `Modes`, `Gates`, `Stop`, `References`) of at most 120 lines, with
its full body moved unchanged into `references/<owner>.md`. Descriptions drop
to at most 40 words. Hard tests enforce the line/word budgets, the five-section
shape, reference existence, and zero duplicated rules across entries.

**Non-goals.** No behavior change, gate weakening, new skill, new mode, or
routing change. Teaching stays centralized in `skills/osp-workflow/teaching.md`
(no per-skill teaching sections). Term lookup is K105 and is out of scope.

## Behavior contract

1. **The body reference is authoritative.** Each entry's original body
   (everything after the front-matter) is moved byte-for-byte to
   `references/<owner>.md`; the entry points to it. No normative sentence is
   deleted or reworded in this batch.
2. **Trigger parity.** The entry's `Trigger` section and description keep every
   old trigger and every "Not for" boundary. The routing matrix in K103 still
   resolves to the same skill.
3. **Gate parity.** The entry's `Gates` points at the shared
   `../osp-workflow/protocol.md` and the unchanged body reference. No gate is
   removed or weakened; the stop conditions stay in the body.
4. **Teaching parity.** Client-facing explanations still follow
   `../osp-workflow/teaching.md`; `osp-why` remains the explanation entry.
5. **Evidence.** The existing full suite stays green after path updates; the
   new budget test enforces the surface.

## Current inventory

- 29 registered `SKILL.md` files, 3,282 lines total.
- Entries over the 120-line budget: `osp-build` (289), `osp-code-review` (222),
  `osp-problem-definition` (196), `osp-triage` (193), `osp-integrated-acceptance`
  (143), `osp-algorithm` (141), `osp-decompose` (123), `osp-codebase-design`
  (121), `serena` (299).
- Descriptions range from 30 to 87 words; most exceed the 40-word budget.
- 14 normalized duplicate sentence groups across entries (shared gate pointers,
  the merged-reference table header, and repeated "no handoff" / attention
  lines).
- No reference file exceeds 300 lines.
- 26 merged references and 4 internal contracts already exist from K103.

## Target structure

```text
skills/<owner>/
  SKILL.md              # <= 120 lines; Trigger / Modes / Gates / Stop / References
  references/<owner>.md # the unchanged full body (authoritative)
  references/osp-*.md   # absorbed modes (K103)
  routes/*.md           # work-type routes (unchanged)
skills/osp-workflow/    # protocol, teaching, roundtable, attention, watchdog,
                        # worklog, extension (not skills)
```

### Entry skeleton

```markdown
# <Title>

<one-line purpose>

## Trigger

- Use when ...
- Not for ...

## Modes

| Mode | Reference |
|---|---|
| full | `references/<owner>.md` |
| <absorbed mode> | `references/osp-<skill>.md` |
| route | `routes/<route>.md` |

## Gates

- Shared gates: `../osp-workflow/protocol.md`.
- The full contract in `references/<owner>.md` is authoritative.

## Stop

- Stop at the boundary in the full contract; never self-accept.

## References

- Full contract: `references/<owner>.md`
- ...
```

### Budgets and allowlist

- Entry: <= 120 lines; atom entries (`osp-arm`, `osp-board`, `osp-status`,
  `osp-why`) <= 60.
- Description: <= 40 words.
- Reference: <= 300 lines.
- Duplicate detection compares normalized sentences (lowercase, whitespace and
  punctuation normalized, length >= 30) across entry `SKILL.md` files. The
  five skeleton pointer lines are allowlisted because they are structural, not
  duplicated rules; every other duplicated sentence is a failure.

## Batch plan

| Batch | Kind | Change | Baseline check | Rollback |
|---|---|---|---|---|
| B0 | baseline | Record line/word/duplicate counts; write this Spec | full suite, counts above | revert the Spec |
| B1 | expand | Copy each body after front-matter to `references/<owner>.md`; keep the old `SKILL.md` untouched | full suite green; 29 body references | delete the body references |
| B2 | migrate | Replace each `SKILL.md` with the five-section skeleton and the mode table | full suite green after path updates; headings and budgets pass | restore `SKILL.md` from B1 |
| B3 | migrate | Trim descriptions to <= 40 words; remove duplicated rule lines from entries | routing triggers present; duplicate test passes | restore descriptions from B2 |
| B4 | verify | Add the budget/duplicate/reference test; update body-reading tests to the references | full suite, docs index, SAD | revert the test batch |
| B5 | write-back | SAD 05 note, README counts, board row, K105 pointer | docs index, SAD | revert the docs commit |

## Baseline evidence

At B0: 29 entries, 3,282 lines, 9 over 120; descriptions 30–87 words; 14
duplicate normalized sentence groups; 0 references over 300 lines. Existing
suite: 419 passed, 2 skipped.

## Acceptance criteria

- [x] 29 entries; every entry has `## Trigger`, `## Modes`, `## Gates`,
      `## Stop`, `## References` in order.
- [x] Every entry is <= 120 lines; the four atom entries are <= 60 lines.
- [x] Every description is <= 40 words and keeps its main triggers and "Not for".
- [x] Every entry's `references/<owner>.md` exists and is non-empty; every
      referenced file exists; no reference exceeds 300 lines.
- [x] The duplicate test reports zero non-allowlisted duplicated sentences.
- [x] The existing suite (updated paths) is green; docs index and SAD checks pass.
- [x] No behavior change: no gate, stop condition, route, or trigger is removed.

## Verification result (2026-12-11)

- 29 entries: every one has the five sections in order; the largest entry is
  42 lines; the four atom entries are 34–36 lines.
- Descriptions: 14–26 words; all under the 40-word budget.
- 29 body references under `references/<owner>.md`, all non-empty and at most
  294 lines.
- Budget test: five sections, entry/atom line budgets, description words,
  reference existence/size, referenced-path existence, and zero
  non-allowlisted duplicate sentences (6 tests).
- Full suite: `425 passed, 2 skipped`; docs index and SAD checks pass.

## Review and write-back

Reviewer verdict and worklog path in the K104 worklog. SAD 05 gets a one-line
note that entries are thin routers to authoritative body references; README
counts update; the board row moves to done; K105 owns the `osp-why` term lookup.

## Out of scope

- K105 term lookup and any new teaching behavior.
- Any behavior change, new gate, new route, new skill, or routing change.
