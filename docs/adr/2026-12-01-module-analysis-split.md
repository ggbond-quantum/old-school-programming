# ADR: Split module analysis into TopoCodology

- Date: 2026-12-01
- Status: accepted; the console referenced in the target state was later removed by [2026-12-01-remove-console](2026-12-01-remove-console.md)
- Supersedes: nothing; narrows [2026-12-01 OSP scope after Orca](2026-12-01-osp-scope-after-orca.md) item 5(c)

## Context

The Orca comparison leaves OSP owning governance: role packages, work logs, documents, gates, beginner explanations, and architecture evaluation. Module analysis (`osp-graph` / `osp-eval`) sits inside OSP, but it is not role- or skill-specific: it analyses any Python repository, has its own stdlib-only tests, and is useful to Orca, other agents, CI, and a plain terminal.

Keeping it in OSP couples two unrelated release cycles. The import graph and metrics change when the analyser changes; roles, skills, and gates change when the process changes. The OSP installer must also ship analyser code, and the OSP console must render a module view. The author decided on 2026-12-01 to extract module analysis as an independent project rather than keep growing the OSP surface.

Name: **TopoCodology** — a blend of *topology* and *code*; repository and package name `topocodology`, CLI `topo`. Earlier candidates were Topos, Weft, and Sheaf.

## Decision

1. **Extract the L0.5 import-graph and module-evaluation capability into a standalone project, TopoCodology.** TopoCodology is a zero-dependency Python CLI with its own repository, tests, version, skills, and documentation. It owns `extract_imports`, Louvain, PageRank, mermaid/DOT rendering, MQ/TurboMQ, MoJoFM, and reference-partition validation.
2. **JSON is the contract.** `topo graph` / `topo eval` emit a machine-readable JSON document plus optional Markdown/DOT renderings. Analysis of an empty or unparseable repository is a valid no-signal result and still exits 0; usage errors exit non-zero.
3. **OSP consumes TopoCodology only through the CLI and JSON.** No Python import, no vendored copy, no shared database. A consumer passes `--root` and `--out`; TopoCodology never reads OSP state or assumes `.osp/`.
4. **Remove module analysis from OSP.** Remove the `osp graph` / `osp eval` verbs, `scripts/osp_graph.py`, `scripts/osp_eval.py`, the module server API, module DB writes, the console Modules view, and the `osp-graph` / `osp-eval` skills. Existing `graph_snapshots` / `modules` / `module_edges` tables and rows are frozen history: no new rows, no destructive migration in this change.
5. **OSP keeps the minimum runtime that serves roles and skills.** Roles, skills, work logs, commit gate, evidence gate, kanban, document pipeline, installer, and the Roles/Work logs console remain. "Role documents and skill specifications" is the product focus; the local runtime is infrastructure for them, not a second analyser.
6. **`osp_init` keeps its L0 directory snapshot.** That is a bootstrap inventory (directory-level file counts), not import analysis. Its text should point to TopoCodology for deeper analysis instead of promising an in-tree L1 path.
7. **TopoCodology owns its skills and history.** The `/osp-graph` and `/osp-eval` skills move to TopoCodology (renamed to its namespace). OSP may mention TopoCodology in capability routing as an optional external tool; it never ships a copy.

## Alternatives considered

- **Keep module analysis in OSP** — rejected: it couples release cycles and forces a general-purpose analyser into the role/console surface.
- **Move all executable runtime out, leaving only Markdown** — rejected for this ADR: gates, work logs, and the installer are the governance value Orca does not provide; that larger shrink needs its own decision.
- **Depend on archex instead** — rejected: archex is optional and Windows/WSL-bound; the zero-dependency import-level tool must stay available offline.
- **Monorepo package instead of a separate repository** — rejected: the author wants an independent project, version, and distribution.

## Consequences

- Positive: each project has one reason to change; TopoCodology can be reused by Orca, other agents, and CI; OSP's installer and console get smaller; the governance boundary becomes explicit.
- Negative / costs: two repositories and release cycles; `osp graph` / `osp eval` become breaking removals (users must install TopoCodology); the console loses the Modules view; OSP's generated `.osp/context/graphs` and `metrics` become stale unless TopoCodology is pointed at that directory.
- Risks: parity drift during extraction; hidden imports of `scripts.osp_graph` in the server or tests; stale references in skills, docs, and the packaged plugin. The Spec must prove zero remaining references and run a parity check on this repository.
- Follow-ups: migration Spec, TopoCodology scaffold and tests, OSP removal, packaging/version bump, README/TRD/PRD updates, deprecation note for `osp graph|eval`.
