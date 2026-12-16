# Architecture Review Rubric — 12 Dimensions

Use with `../SKILL.md`. Dimension names follow `docs/intent/architecture.md`;
render them in the client's language.

| # | Dimension | Core question | Evidence to look for | Typical defects | Suggestion pattern |
|---|---|---|---|---|---|
| 1 | Business and strategy fit（业务与战略匹配度） | Does the architecture support the current and near-term business? | Actors, capabilities, external systems, scope | A component with no business owner; a missing actor or external system | Add the missing actor/system; tie each container to a capability |
| 2 | Quality attributes / NFRs（质量属性） | Are performance, availability, scalability, security, observability, testability addressed? | Quality notes, redundancy, scaling units, monitoring points | NFRs implied but never shown; no targets | Add one measurable target per critical NFR; show the mechanism |
| 3 | Structure and coupling（结构与耦合） | Are boundaries clear and dependencies controlled? | Containers, modules, dependency arrows, shared data | Cyclic dependencies; a shared database as an integration bus; layer-only components | Split the cycle; name each boundary's owner; replace hidden coupling with a contract |
| 4 | Evolvability and changeability（演进性） | Can the system change in small, reversible steps? | Seams, versioned contracts, migration path, feature flags | One irreversible cut-over; no migration path | Add a seam or a phased migration; mark the reversible decision |
| 5 | Delivery efficiency and org fit（交付效率与组织匹配） | Does the architecture match the team and delivery model? | Team ownership per container, deployment units, handoffs | One container owned by everyone; a deployment unit larger than a team | Align ownership with containers; reduce cross-team handoffs |
| 6 | Operations and run capability（运行与运维） | Can it be deployed, monitored, debugged, recovered? | Environments, health checks, logs/metrics/traces, failover | No observability points; no failure or recovery path | Add the missing runtime view; name the signal and recovery action |
| 7 | Data and integration（数据与集成） | Are data ownership, consistency, lifecycle, integration clear? | Stores, producers/consumers, contracts, sync/async flows | Multiple writers; unclear source of truth; no failure path | Name one owner per data set; show the contract and failure path |
| 8 | Cost and resource efficiency（成本与资源效率） | Is the total cost and complexity justified? | Infrastructure nodes, scaling assumptions, managed services | Over-provisioned topology; unnecessary components | Remove or merge the component; state the cost driver and trade-off |
| 9 | Risk, security, compliance（风险与安全） | Are trust boundaries, secrets, compliance addressed? | Zones, identity, secrets, data classification, audit points | No trust boundary; secrets implied; no audit trail | Draw the boundary; name the identity and secret mechanism; add the audit point |
| 10 | Technology selection and ecosystem（技术选型） | Are the choices mature, compatible, reversible? | Named technologies, versions, integration points, exit path | Fashion-driven choice; no exit path; incompatible versions | State the selection reason and exit path; flag the lock-in |
| 11 | Governance and decision quality（治理与决策） | Are decisions recorded, reviewed, executable? | Decision log, ADR links, ownership, review points | Decisions implied but not recorded; no owner | Record the decision and its owner; add the review point |
| 12 | Evaluation method（评估落地方法，meta） | Is the review scenario-driven, evidence-driven, trade-off-aware? | The review itself: scenarios, evidence, trade-offs | A checklist with no scenario; a verdict with no evidence | State the scenario and evidence; present the trade-off, not a score |

## Status and evidence discipline

- `evidenced`: the diagram shows enough to judge.
- `not shown`: relevant but absent; usually suggest "add it".
- `needs input`: judgment depends on information outside the diagram.
- `not applicable`: out of scope for this system.

Rules: cite element or relationship names, not page coordinates; a
`not shown` row is a defect only when the dimension is critical for the
stated scenario; dimension 12 judges the review, never scores the diagram;
prefer three to five high-impact issues over many minor gaps.

## Priority rule

Rank issues: (1) wrong boundary or missing critical element; (2) cross-diagram
contradiction; (3) missing NFR mechanism or failure path; (4) naming,
labeling, or readability gap. The first three to five become "Top issues".