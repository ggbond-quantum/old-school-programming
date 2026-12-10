---
name: ext-<id>
description: '<Discipline name> checks for the stages named in .osp/extensions.json. Use only when the extension is enabled for the work item. Not a workflow, a gate, or a replacement for the OSP route.'
---

# <Discipline Name>

## When to use

The extension is enabled in `.osp/plan.md` and the current stage is one of its
`stages`. Otherwise do nothing.

## Inputs

- The active primary document and the stage checklist.
- The extension entry in `.osp/extensions.json`.

## Checks

- <check 1: a concrete, verifiable action>
- <check 2>

## Document requirements

- `<glob>` must contain `<required section>`.

## Evidence

- <the artifact or command output that proves each check>

## Boundaries

- No behavior change outside the discipline.
- No executable hooks; this skill is a reference.
- No override of the route's existing gates.
