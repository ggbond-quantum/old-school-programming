# Architecture Diagram Types

What each diagram family should show, and what to check before judging it.
Use this with `references/osp-architecture.md`.

## C4

| Level | Should show | Check |
|---|---|---|
| Context | People, the system in scope, external systems, and their relationships | Every actor and external system is named; the system boundary is explicit |
| Container | Applications, data stores, and the technology choice per container | Every container has a responsibility and a technology; no container without a caller |
| Component | Components inside one container and their responsibilities | Components map to real responsibilities; no component is a mere layer label |
| Code | Classes or modules for one component | Use only when the decision needs it; code-level detail is usually out of scope |

## UML

- **Class**: classes, key attributes, relationships, multiplicity, inheritance.
  Check whether the relationships match the domain vocabulary.
- **Component**: components, provided/required interfaces, dependencies. Check
  dependency direction and cycles.
- **Deployment**: nodes, artifacts, environments, network links. Check whether
  every container appears on a node and every runtime dependency has a link.
- **Sequence**: participants, messages, ordering, synchronous/asynchronous
  calls, failure paths. Check whether the happy path and at least one failure
  path are shown.
- **Activity/state**: states or actions, transitions, guards, start/end. Check
  whether every state is reachable and every transition has a trigger.

## Data and integration

- Data owners, stores, producers, consumers, and the direction of flow.
- Contracts: API, event, file, or shared database; sync vs async.
- Consistency: transaction boundaries, retries, idempotency, and duplicate
  handling.
- Failure paths: timeout, retry, dead letter, and partial failure.

## Infrastructure topology

- Environments, nodes, clusters, network zones, and the deployed units.
- Scaling, redundancy, health checks, and the observability points.
- Secrets, identity, and the trust boundaries between zones.
- Capacity assumptions and the single points of failure.

## Cross-diagram checks

When several diagrams are supplied, compare:

1. **Names** — the same element keeps one name and one spelling.
2. **Boundaries** — a component sits inside the same container or zone.
3. **Data flows** — an arrow in one diagram is not contradicted in another.
4. **Deployment mapping** — every container has a runtime home; every node hosts
   a named artifact.
5. **Coverage** — a diagram family named by the client is present or explicitly
   missing.

## Normalization notes

- Image input: if labels are illegible or arrows are ambiguous, stop and ask
  for a text-format diagram or a clearer image.
- Text input: keep the source notation; do not translate Mermaid to PlantUML
  unless the client asks.
- Mixed input: treat each diagram as its own source, then run the cross-diagram
  checks.
