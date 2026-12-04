---
id: trd-<yyyy-mm-dd>-<change-slug>
type: trd
work_item: <K<n>>
status: draft
supersedes: null
owner: architect
created: <yyyy-mm-dd>
---

<!--
Template: change-level TRD (one file per change) | Word budget: aim <= 600 words.
This is a technical requirement for one Feature or Bug change, not a project-level
architecture document. The current architecture lives in docs/sad/.
-->

# Change TRD — <title>

- Date: <yyyy-mm-dd>
- Work item: <K<n>>
- Related Spec: <docs/specs/...>
- Related ADR(s): <docs/adr/... or none>

## Context

<What change is being made, why now, and which user or system problem it solves.
Link the Spec and any framing record.>

## SAD views touched

| SAD view | What changes | Why |
|---|---|---|
| <05_building_block_view / 06_runtime_view / views/data-and-state / none> | <new block, changed flow, or contract> | <decision or requirement> |

If no SAD view changes, write "No architecture change" and say why.

## Interfaces and data

- Public interfaces: <files, formats, commands, or "none">
- Data/state: <new fields, migrations, or "none">
- Compatibility: <backward compatibility, deprecations, or "none">

## Constraints

- <Technical constraints, conventions, performance limits, platform limits>
- <Relevant ADRs and the invariants they impose>

## Alternatives considered

| Alternative | Why rejected |
|---|---|
| <Option A> | <Reason> |
| <Option B> | <Reason> |

## Test strategy

- RED evidence: <the failing test or reproduction>
- GREEN evidence: <the test command and expected result>
- Regression scope: <what must not break>

## Rollout and rollback

- Rollout: <steps, flags, or "normal merge">
- Rollback: <revert, containment, or "revert the commit">
- Monitoring: <what to watch after merge>

## Links

- SAD: <docs/sad/index.md>
- ADR: <path or none>
- Spec: <path>
- Evidence: <commit / test output / worklog>
