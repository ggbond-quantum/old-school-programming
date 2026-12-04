---
type: sad
version: <version>
applies_to: <version>
---

<!--
Template: SAD index | Word budget: aim <= 400 words.
The SAD is the living top-level architecture document. Keep only type/version
front-matter; the docs index infers the id, status, and work item.
-->

# Software Architecture Document — <project>

- Status: living
- Applies to: <version>
- Owner: architect (sole writer)
- Decision record: <link to the ADR that introduced or last changed the SAD>

## In one sentence

<What the system is and what it is for.>

## Reading paths

### What is the system made of?

1. [01 Introduction and goals](01_introduction_and_goals.md)
2. [03 Context and scope](03_context_and_scope.md)
3. [05 Building block view](05_building_block_view.md)
4. [08 Crosscutting concepts](08_crosscutting_concepts.md)
5. [12 Glossary](12_glossary.md)

### How does a change flow?

1. [04 Solution strategy](04_solution_strategy.md)
2. [06 Runtime view](06_runtime_view.md)
3. [views/data-and-state.md](views/data-and-state.md)
4. [09 Architecture decisions](09_architecture_decisions.md)

### Where are the gates?

1. [06 Runtime view](06_runtime_view.md)
2. [04 Solution strategy](04_solution_strategy.md)
3. [10 Quality requirements](10_quality_requirements.md)
4. [11 Risks and technical debt](11_risks_and_technical_debt.md)

## View map

| View | Question |
|---|---|
| 01 Introduction and goals | Why does the system exist and what counts as success? |
| 02 Architecture constraints | What must never be violated? |
| 03 Context and scope | What is inside and what does it only talk to? |
| 04 Solution strategy | What are the few ideas that make the design work? |
| 05 Building block view | What are the parts and how do they fit together? |
| 06 Runtime view | How does work flow, including attention, dispatch, merge, and failure handling? |
| 07 Deployment view | How is the system installed, versioned, upgraded, and run? |
| 08 Crosscutting concepts | Which rules apply everywhere? |
| 09 Architecture decisions | Which decisions are current, and how are conflicts resolved? |
| 10 Quality requirements | How do we know the system is good enough? |
| 11 Risks and technical debt | What can go wrong, and what are we carrying? |
| 12 Glossary | What do the terms mean? |
| views/data-and-state.md | Where is truth stored, who writes it, and how is it rebuilt? |

## Document hierarchy

SAD (current architecture) → ADR (latest decisions) → change TRD (per change) →
Spec (acceptance) → PRD (product) / Plan (sequencing).

## Conflict rule

The latest accepted architecture decision wins. The SAD is a synthesis, not a
decision source; a SAD text edit alone cannot override an ADR or a decision-log
entry.

## Update and release

Update the affected views at write-back. At release, move `version` and
`applies_to` together with the software version and run the SAD check. A trivial
change records "no architecture change" and does not edit the SAD.
