---
id: trd-<yyyy-mm-dd>-<title-slug>-conventions
type: trd
work_item: <K<n>>
status: draft
supersedes: null
owner: <role-id>
created: <yyyy-mm-dd>
---

<!--
Template: TRD/conventions (code-writing rules) | Standing rules <= 300 words; use examples, not prose.
Engineers read this before writing code; hooks and reviews treat it as the baseline.
-->

# Code conventions — <TRD title>

## Naming

- Variables: <rule — e.g., descriptive snake_case, no single letters except loop indices>
- Functions: <rule — e.g., verb_first, name says what it returns>
- Modules / packages: <rule>
- Files: <rule — e.g., <role>-<feature>.py, lowercase-hyphenated>
- Constants: <rule — e.g., UPPER_CASE at module top>

## Formatting & tooling

- Formatter: <tool + invocation command>
- Linter: <tool + invocation command>

## Prohibited

- <e.g., unnecessary advanced constructs (old-school rules)>
- <e.g., renaming working variables without cause>
- <e.g., defensive code nobody asked for>

## Examples

```python
# good
<example honoring every rule above>

# bad — which rule it breaks
<counter-example>
```
