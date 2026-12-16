# Architecture Diagram Types

What each family should show and what to check. Use with `../SKILL.md`.

## C4

| Level | Should show | Check |
|---|---|---|
| Context | People, the system in scope, external systems, relationships | Every actor and external system named; boundary explicit |
| Container | Applications, data stores, technology per container | Each container has a responsibility and a technology; none without a caller |
| Component | Components inside one container and their responsibilities | Real responsibilities, not layer labels |
| Code | Classes or modules for one component | Only when the decision needs it |

## UML

- **Class**: classes, key attributes, relationships, multiplicity,
  inheritance; relationships match the domain vocabulary.
- **Component**: provided/required interfaces, dependencies; check direction
  and cycles.
- **Deployment**: nodes, artifacts, environments, links; every container on a
  node, every runtime dependency linked.
- **Sequence**: participants, messages, ordering, sync/async, failure paths;
  happy path plus at least one failure path.
- **Activity/state**: states, transitions, guards, start/end; every state
  reachable, every transition triggered.

## Data and integration

- Owners, stores, producers, consumers, flow direction.
- Contracts: API, event, file, shared database; sync vs async.
- Consistency: transaction boundaries, retries, idempotency, duplicates.
- Failure paths: timeout, retry, dead letter, partial failure.

## Infrastructure topology

- Environments, nodes, clusters, zones, deployed units.
- Scaling, redundancy, health checks, observability points.
- Secrets, identity, trust boundaries between zones.
- Capacity assumptions and single points of failure.

## Cross-diagram checks

1. **Names** — one name and spelling per element.
2. **Boundaries** — a component sits in the same container or zone.
3. **Data flows** — no arrow contradicted in another diagram.
4. **Deployment mapping** — every container has a runtime home; every node
   hosts a named artifact.
5. **Coverage** — a client-named family is present or explicitly missing.

## Normalization notes

- Illegible labels or ambiguous arrows: stop, ask for text source or a
  clearer image.
- Keep the source notation; no Mermaid-to-PlantUML translation unless asked.
- Mixed input: treat each diagram as its own source, then cross-check.