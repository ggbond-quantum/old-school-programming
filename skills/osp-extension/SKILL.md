---
name: osp-extension
description: 'Internal contract for the declarative OSP extension registry: how a software-engineering discipline declares stages, checklist items, document requirements, and an optional skill in .osp/extensions.json, how the plan opts in, and how scripts/osp_extension.py validates it. Loaded by the workflow; no user trigger, no executable hooks, no new work type.'
---

# OSP Extension Interface

## Overview

The extension interface lets a future software-engineering discipline (system
analysis, architecture design, testing, operations) attach to the existing seven
workflows without editing their route cores. It is **declarative**: the registry
states what the discipline requires; nothing runs.

- **Cross-cutting**: no eighth work type.
- **Opt-in**: an extension applies only when the work item names it in
  `.osp/plan.md`.
- **No execution**: no scripts, no hooks; a discipline that needs automation is
  a normal Feature or Refactor item.

## Files

- `.osp/extensions.json` — the registry (schema version 1), committed.
- `.osp/plan.md` — one `- Extensions: <id>, ...` line; `none` by default.
- `scripts/osp_extension.py` — `check` and `list`, standard library only.
- `templates/extension/registry.example.json` — a copy-ready entry.
- `templates/extension/discipline-skill.md` — the discipline-skill skeleton.
- `skills/ext-<id>/SKILL.md` — the default location for an extension skill.

## Registry schema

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

| Field | Required | Rule |
|---|---|---|
| `id` | yes | `^[a-z][a-z0-9-]*$`, unique |
| `title` | yes | Non-empty |
| `stages` | yes | Non-empty subset of `framing`, `specify`, `architecture`, `execute`, `review`, `accept`, `close` |
| `enforcement` | yes | `advisory` (checklist only) or `required` (blocking once enabled) |
| `skill` | no | Repository-relative existing `SKILL.md` |
| `checks` | no | 1–8 non-empty strings |
| `documents` | no | 1–8 objects: non-empty `glob`; `required_sections` 1–8 strings starting `## ` |
| `notes` | no | String |

Unknown keys are errors, so the schema stays honest. A missing registry means no
extensions.

## Activation

The route lead records one line in `.osp/plan.md` (the worker lead for a
delivery item, the decision lead for architecture/algorithm):

```
- Extensions: uml-oo-analysis
```

`none` or a missing line means no extension. Only registered ids may be enabled;
an unknown id is an error. Enabling is the client's opt-in; registration alone
never enforces anything.

## Stage application

At the start of the item, run:

```
python scripts/osp_extension.py check
```

When the plan enables ids and the check fails, stop the item as
`BLOCKED: invalid extensions`. When the check passes, load the extension's
`skill` and apply the following at each matching stage:

| Stage | Apply |
|---|---|
| `framing` | Add the extension's `checks` to the framing checklist; require its document sections on the framing artifact |
| `specify` | Add checks to the Spec/PRD checklist; require the declared sections |
| `architecture` | Add checks to the ADR/SAD work; require the declared analysis sections |
| `execute` | Add checks to the implementation checklist |
| `review` | Add checks to the review matrix; the reviewer verifies them |
| `accept` | Add checks to the acceptance evidence table |
| `close` | Add checks to the write-back checklist |

An `advisory` extension adds checklist items only. A `required` extension blocks
the stage until its checks pass and its document sections exist. Without an
enabled extension, stage behavior is unchanged.

## Adding a discipline

1. Copy `templates/extension/discipline-skill.md` to
   `skills/ext-<id>/SKILL.md` and write the method.
2. Copy the entry from `templates/extension/registry.example.json` into
   `.osp/extensions.json`; set `id`, `title`, `stages`, `skill`, `checks`,
   `documents`, and `enforcement`.
3. Run `python scripts/osp_extension.py check`.
4. Enable it for a work item by adding `- Extensions: <id>` to `.osp/plan.md`.
5. Run `python scripts/osp_extension.py list` to confirm the state.

## Validator

```
python scripts/osp_extension.py check [--root <repo>]
python scripts/osp_extension.py list  [--root <repo>]
```

`check` prints `extensions: OK (n registered, m enabled)` or every error and
exits 1. `list` prints each extension as `enabled` or `available`. Neither
command edits files.

## Boundaries

- No executable hooks, script plugins, remote registry, UI, or new work type.
- No discipline implementation here; this skill owns the contract only.
- No silent activation: the plan line is the opt-in.
- No edits by the validator; it only reports.

## Done and evidence

- The registry validates; the enabled set is the one named in the plan.
- The applied checks and document sections appear at the matching stages.
- Evidence: the `check` output, the enabled ids, and the stage checklist that
  cites them.
