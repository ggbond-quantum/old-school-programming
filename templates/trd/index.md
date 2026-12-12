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
Template: change-level TRD index | Role: navigation and scale rules only.
A TRD is a per-change technical requirement approved before implementation —
never a living document and never a project-level architecture authority
(the current architecture lives in docs/sad/).
External guide: wudiclann/project_docs, TRD_Guide_zh.md
(https://github.com/wudiclann/project_docs/blob/main/technical_requirement_document/TRD_Guide_zh.md).
-->

# Change TRD — scale tiers and chapter map

## Front-matter

Copy the front-matter block above into every TRD (the quick single file, or the
`index.md` of a standard/full directory).

## Scale table

| Scale | Technical span | Chapters | Form | Word budget |
|---|---|---|---|---|
| quick | one interface, algorithm, or store | 01, 02, 10, 11 | ONE single file `docs/trd/<yyyy-mm-dd>-<slug>.md` | ≤ 300 |
| standard | several chapters in one subsystem | 01–05 + 10, 11, 13, 14 (+ optional 06, 07, 08, 09, 12) | directory `docs/trd/<yyyy-mm-dd>-<slug>/` | ≤ 600 |
| full | a cross-system or route-replacing change | all 15 | directory `docs/trd/<yyyy-mm-dd>-<slug>/` | ≤ 1200 |

- The scale follows the technical span of the change, not the work-item tier;
  upward adjustment is allowed, downward is not.
- **Create only the chapters your scale includes**; leave the rest uncreated.
- The quick tier stays a single file named `docs/trd/<yyyy-mm-dd>-<slug>.md`
  with sections 01/02/10/11 inline; standard and full are directories with one
  file per chapter.

## File map

| File | Chapter | Tier marker |
|---|---|---|
| [01_scope.md](01_scope.md) | Scope, Spec traceability, constraints | [quick+] |
| [02_sad-impact.md](02_sad-impact.md) | SAD views touched + alternatives | [quick+] |
| [03_data-model.md](03_data-model.md) | `.osp` state files, entities, lifecycle | [standard+] |
| [04_behavior.md](04_behavior.md) | Key rules, lifecycle, failure behavior | [standard+] |
| [05_interfaces.md](05_interfaces.md) | Interfaces and data | [standard+] |
| [06_events.md](06_events.md) | Events and messages | [optional] |
| [07_file-safety.md](07_file-safety.md) | File safety and sandbox boundary | [optional — mandatory when files outside the repo can be touched] |
| [08_nfr.md](08_nfr.md) | Non-functional requirements | [optional] |
| [09_observability.md](09_observability.md) | Observability | [optional] |
| [10_test-strategy.md](10_test-strategy.md) | RED / GREEN / regression | [quick+] |
| [11_rollout-rollback.md](11_rollout-rollback.md) | Rollout, rollback, monitoring | [quick+] |
| [12_risks.md](12_risks.md) | Risks | [optional] |
| [13_write-back-ownership.md](13_write-back-ownership.md) | Write-back ownership | [standard+] |
| [14_review-checklist.md](14_review-checklist.md) | Review checklist | [standard+] |
| [15_links-revision-log.md](15_links-revision-log.md) | Links and revision log | [full] |
