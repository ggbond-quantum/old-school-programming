---
id: spec-2026-12-10-osp-extension-interface
type: spec
work_item: K98
status: satisfied
supersedes: null
owner: pm
created: 2026-12-10
size: T-medium
traces_to: adr-2026-12-10-osp-extension-interface
---

# Spec: OSP Extension Interface

- Date: 2026-12-10
- Status: draft
- Decision: [ADR extension interface](../adr/2026-12-10-osp-extension-interface.md)
- Size history: `T-medium @ intake (new contract, validator, templates, tests;
  no product code, dependency, or workflow type)`
- Framing: D8 answered; census closed in
  `.osp/context/grill/K98-extensibility.md`

## Background

Task 5 of `docs/intent/new_structure.md`: reserve an interface for future
software-engineering disciplines (system analysis, architecture design, testing,
operations) without implementing them. The client chose a declarative registry,
a cross-cutting layer, opt-in activation, and stage checkpoints plus document
requirements and optional discipline skills (for example, UML object-oriented
analysis).

## Changes

| File | Change |
|---|---|
| `.osp/extensions.json` | Empty schema-v1 registry. |
| `scripts/osp_extension.py` | Standard-library validator and lister: schema, enums, unique ids, skill existence, enabled ids in `.osp/plan.md`. |
| `skills/osp-extension/SKILL.md` | Internal contract: schema, activation line, stages, how a stage applies checks/documents/skill, validator usage. |
| `skills/osp-workflow/SKILL.md`, `protocol.md` | Read the registry at stage 0; at each matching stage apply enabled checks, document requirements, and the attached skill; invalid enabled registry blocks. |
| `skills/osp-architecture/routes/architecture-decision.md`, `skills/osp-algorithm/routes/algorithm-decision.md` | The decision lead reads and applies the same registry rules on the decision routes. |
| `templates/extension/registry.example.json`, `templates/extension/discipline-skill.md` | Copy-ready registry entry and discipline-skill skeleton. |
| `docs/sad/05_building_block_view.md`, `08_crosscutting_concepts.md`, `09_architecture_decisions.md` | Record the extension point, its stages, and the decision-log row. |
| `docs/README.md` | Name the registry, the validator, and the opt-in line. |
| `tests/test_osp_extension.py` | Validator, activation, contract, and template tests. |

## Registry contract (schema version 1)

```json
{
  "schema_version": 1,
  "extensions": [
    {
      "id": "uml-oo-analysis",
      "title": "UML object-oriented analysis",
      "stages": ["architecture", "specify"],
      "skill": "skills/ext-uml-oo-analysis/SKILL.md",
      "checks": ["Record the class and sequence views for each changed module"],
      "documents": [
        {"glob": "docs/specs/*.md", "required_sections": ["## Analysis model"]}
      ],
      "enforcement": "advisory",
      "notes": "Optional."
    }
  ]
}
```

- Required: `id` (`^[a-z][a-z0-9-]*$`, unique), `title`, `stages` (non-empty
  subset of `framing|specify|architecture|execute|review|accept|close`),
  `enforcement` (`advisory|required`).
- Optional: `skill` (repository-relative `SKILL.md` that exists), `checks`
  (1–8 non-empty strings), `documents` (1–8 objects with a non-empty `glob` and
  `required_sections` whose entries start with `## `), `notes`.
- Activation: one `- Extensions: <id>, <id>` line in `.osp/plan.md`; `none` is
  the default. Unknown enabled ids are an error.
- A missing registry means no extensions. A present registry is validated when
  the plan enables at least one id; an invalid enabled registry blocks the item
  as `BLOCKED: invalid extensions`.
- `enforcement: required` is blocking only when enabled; `advisory` adds
  checklist items only.
- No executable hooks; the `skill` is loaded as a reference.

## Workflow integration

- Stage 0 reads `Extensions:` from `.osp/plan.md` and runs
  `python scripts/osp_extension.py check` when non-empty and not `none`.
- At a matching stage, the worker lead adds the enabled `checks` to that stage's
  checklist, applies `documents` to the named artifacts, and loads the `skill`.
- Without an enabled extension, the stage behavior is unchanged.
- The validator never edits files; it prints `extensions: OK (n registered,
  m enabled)` or the exact errors and exits 1.

## Acceptance criteria

- [x] `.osp/extensions.json` exists with `schema_version: 1` and an empty
      `extensions` list.
- [x] `scripts/osp_extension.py check` accepts the empty registry and prints
      `extensions: OK (0 registered, 0 enabled)`.
- [x] `check` rejects an unknown stage, an unknown enforcement value, a
      duplicate id, a missing/absolute/traversal/non-`SKILL.md` skill path, a
      malformed or unknown-key `documents` entry, an unknown registry or entry
      key, and an enabled id that is not registered, each with a specific error
      and exit code 1.
- [x] `check` accepts a valid entry with stages, checks, documents, and an
      existing skill; `list` prints each extension as `enabled` or `available`.
- [x] `skills/osp-extension/SKILL.md` documents the schema, the `Extensions:`
      activation line, the stage application rules, the route-lead ownership in
      both delivery and decision routes, and the no-execution rule.
- [x] `skills/osp-workflow/SKILL.md` and `protocol.md` read the registry at
      stage 0 and apply enabled checks, documents, and the skill at matching
      stages; the architecture and algorithm decision routes do the same under
      the decision lead; an invalid enabled registry blocks the item.
- [x] `templates/extension/registry.example.json` and
      `templates/extension/discipline-skill.md` exist and match the schema.
- [x] `docs/README.md`, SAD 05, SAD 08, and the SAD decision log record the
      extension point; the docs index checks and the SAD check passes.
- [x] `tests/test_osp_extension.py` covers the validator, activation, workflow
      contract, and templates; the full suite passes.

## Review

- Independent read-only reviewer, not the producer.
- Verdict: FAIL — 1 Medium (the architecture and algorithm decision routes did
  not read or apply the registry) and 3 Low (unknown keys were ignored inside
  `documents` and at the registry top level; `protocol.md` did not state the
  stage-0 read/check; the tests bound changing labels and missed several
  validator cases).
- Fixes: both decision routes now carry an "Extension checks" section under the
  decision lead; the validator rejects unknown keys at both levels; the protocol
  names the stage-0 read/check; the tests use stable tokens and cover the empty
  registry, `available`, absolute/non-`SKILL.md` paths, unknown keys, and the
  decision routes.
- Re-review verdict: PASS, no open findings.

## Evidence

- Final `uv run pytest -q` → **404 passed, 2 skipped** (214.34 s).
- The extension contract alone → **9 passed** after the review fixes.
- `python scripts/osp_extension.py check` → `extensions: OK (0 registered, 0
  enabled)`; `list` → `extensions: none`.
- `python scripts/osp_docs_index.py check` → `index: OK (201 entries)`.
- `python scripts/osp_sad_check.py` → `sad: OK (15 files, version 0.4.1)`.
- No executable hooks and no real discipline shipped; the registry is empty and
  a missing registry is treated as no extensions.

## Out of scope

- Implementing any real discipline (UML, testing, operations); only the
  interface, templates, and an empty registry ship.
- Executable hooks, script plugins, a new work type, a remote registry, or a
  UI.
- Tasks 2 and 4 of the intent (user/agent skill split, `.mode.json`).
