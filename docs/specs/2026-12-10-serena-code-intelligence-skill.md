---
id: spec-2026-12-10-serena-code-intelligence-skill
type: spec
work_item: K96
status: satisfied
supersedes: null
owner: pm
created: 2026-12-10
size: T-small
traces_to: spec-2026-12-07-capability-routing-minimal
---

# Spec: Serena Code-Intelligence Skill

- Date: 2026-12-10
- Status: draft
- Size history: `T-small @ intake (one new skill document plus pointer edits;
  no product code, schema, dependency, or gate)`

## Background

Task 3 of `docs/intent/new_structure.md`: code investigation currently costs
many whole-file reads, and Serena was only ever initialized — never used for
symbol-level retrieval. The client asks for a `skills/serena` skill that
reminds bots to use Serena when investigating or refactoring code, with the
official tools and language guides folded into the instructions. K85 already
established Serena as an optional capability with a file-reads + grep fallback;
this Spec turns that placeholder into a loadable skill.

## Changes

| File | Change |
|---|---|
| `skills/serena/SKILL.md` | New optional advisory skill: the full official tool catalog (symbol, JetBrains, command, config, file, memory, project-query, REPL, workflow), a summary of every official special guide (C/C++, Unreal Engine, GDScript, Groovy, OCaml, Scala, custom agents, external language servers, ChatGPT/MCPO), project activation, query discipline, read-only OSP rules, and the fallback. |
| `skills/osp-workflow/SKILL.md` | Capability routing names `skills/serena/SKILL.md` when the MCP is present; Serena stays optional. |
| `skills/osp-triage/SKILL.md` | The capability step points to the skill instead of stopping at "Serena is optional". |
| `skills/osp-build/SKILL.md` | Adds the skill to the on-demand inputs for symbol-level location and edits. |
| `skills/osp-refactor/SKILL.md` | Adds the impact-inventory reminder (`find_referencing_symbols`, `find_implementations`) before the baseline. |
| `roles/engineer/SKILL.md` | Engineer reads the skill when the Serena MCP is present; optional, never a blocker. |
| `docs/README.md` | Skills section names `skills/serena` and its fallback. |
| `docs/sad/05_building_block_view.md` | BB3 gains a code-intelligence row for `serena`. |
| `tests/test_osp_serena_skill.py` | Contract test for the skill body, pointers, and fallback wording. |

## Contract

- Serena is optional: a missing MCP records `none` and uses file reads + grep;
  it never blocks a work item and is never installed as part of one.
- The skill is advisory and agent-invoked; it owns no gate, board row, commit,
  merge, or acceptance step.
- Serena is read-only in OSP: navigation, references, and diagnostics only.
  All code edits use the normal file editor and keep the route's discipline
  (TDD RED/GREEN or the refactor behavior baseline), then review.
- The skill names real official tools and links the official tools page and
  special guides; it does not invent capabilities or require a dependency.
- Usage is recorded in the worklog only when it actually ran.

## Acceptance criteria

- [x] `skills/serena/SKILL.md` exists with `name: serena` front matter and a
      description that marks it optional/advisory and not a workflow.
- [x] The skill catalogs every official tool group and names the tools:
      symbol (including the read-only navigation, inspection, and the mutation
      tools marked out of bounds), JetBrains, command, config, file, memory,
      project-query, the optional `serena_repl` interface, and workflow tools.
- [x] The skill names the use cases for investigation/root cause, refactor
      impact inventory, implementation seam location, review, and architecture
      scan, and states when to skip Serena.
- [x] The skill records the fallback (`file reads + grep`), the no-install rule,
      the read-only rule (no Serena edits; all edits use the normal editor),
      the worklog evidence rule, and the "results are pointers, not evidence"
      rule.
- [x] The skill summarizes every official special guide — C/C++, Unreal
      Engine, GDScript, Groovy, OCaml, Scala, custom agents, external language
      server registration, and ChatGPT via MCPO/Cloudflare — with its key setup
      caveat, and keeps at most one source line instead of a link dump.
- [x] `skills/osp-workflow/SKILL.md` and `skills/osp-triage/SKILL.md` point to
      `skills/serena/SKILL.md` while keeping Serena optional.
- [x] `skills/osp-build/SKILL.md`, `skills/osp-refactor/SKILL.md`, and
      `roles/engineer/SKILL.md` carry the reminder.
- [x] `docs/README.md` and `docs/sad/05_building_block_view.md` list the skill.
- [x] The new contract test passes, the full suite passes, the docs index
      checks, and the SAD check passes.

## Review

- Independent read-only reviewer, not the producer; two rounds.
- Round 1: FAIL — 2 Medium (onboarding could write memories; the build pointer
  implied Serena editing) and 3 Low (docs index drift; the test did not assert
  the out-of-bounds contract; the K84 scan was stale). All fixed; re-review
  PASS.
- Round 2, after the rewrite that summarizes all tools and every guide: FAIL —
  2 Medium (`jet_brains_debug` was listed as read-only; REPL mutations were not
  named) and 2 Low (Unreal "does not emit" wording; the tests missed the debug
  and REPL mutations). All fixed; re-review PASS.
- No open findings.

## Evidence

- Final `uv run pytest -q` → **395 passed, 2 skipped** (307.83 s).
- The new skill contract alone → **10 passed** after the review fixes.
- `python scripts/osp_docs_index.py check` → `index: OK (198 entries)`.
- `python scripts/osp_sad_check.py` → `sad: OK (15 files, version 0.3.9)`.
- The two independent review rounds are recorded in `## Review`; both ended in
  PASS with no open findings.
- The Serena MCP is not installed in this environment; every runtime claim is
  documentation-only and the skill keeps the optional fallback.

## Out of scope

- Tasks 2, 4, and 5 of the intent: the user/agent skill split, `.mode.json`
  single-agent compatibility, and the extensibility interface.
- Installing, configuring, or requiring the Serena MCP; changing the
  capability scanner; Serena memories as a document store.
