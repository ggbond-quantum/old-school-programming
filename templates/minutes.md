---
id: minutes-<yyyy-mm-dd>-<title-slug>
type: minutes
date: <yyyy-mm-dd>
work_item: <K<n> or omit when standalone>
status: draft
supersedes: null
owner: <moderator role-id>
created: <yyyy-mm-dd>
---

<!--
Template: Roundtable minutes | Word budget: aim <= 500 words.
Naming: docs/meetings/<yyyy-mm-dd>-<title>.md.
The minutes record one `osp-party-mode` session. Conclusions reach an ADR only
through the AM handoff to the owning writer skill; the room never writes the
ADR itself. Trigger contract: skills/osp-workflow/roundtable.md.
-->

# Minutes: <title>

- Date: <yyyy-mm-dd>
- Trigger: user-requested / must-propose (scenario #<n> from roundtable.md)

## Topic

<The one question the room was asked to dig into, in one or two sentences.>

## Cast

<The two to four role ids in the room and, in one line each, the stance each
brought. Name the devil's advocate if the consensus check appointed one.>

## Main conflicts

<The real disagreements, persona by persona, each with its evidence reference
or marked as opinion. Include the consensus-check result: why the room
clashed, or why there was no opposition at all.>

## Conclusions

<Only evidence-backed decisions, one per row. Each carries the evidence that
earned its seat: file:line, data, or precedent.>

| Decision | Owner | Evidence | Next action |
|---|---|---|---|
| <what the room settled> | <role-id> | <file:line / data / precedent> | <one concrete step> |

## Unresolved

<What the room surfaced but could not settle, including beliefs that survived
argument without evidence. Hand these to a Spec, an Experiment child, or a
later round — do not let them silently become decisions.>

## Next action

<One concrete step with its invocation: `osp-prd`, `osp-architecture-design`,
`osp-build`, or a board row. If this room served a decision gate, name the
writer skill the AM hands off to and the ADR/Algorithm Note that will carry
the conclusions.>
