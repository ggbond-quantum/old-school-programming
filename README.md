# OSP — Old-School Programming

> 质疑古法编程，理解古法编程，超越古法编程
>
> *Question the old school. Understand the old school. Transcend the old school.*

OSP is a Trae plugin that constrains how AI writes code: beginners can see what the AI is doing at every step, machine gates block unauthorized initiative, and an evidence gate defines what "done" means.

For two audiences: **programming beginners** lost in vibe coding, and **newcomers to software development** accumulating tech debt through wish-driven coding.

## Install (Trae, project-level)

1. **Enable hooks**: Settings > Hooks > Configuration > Project > Enable (this repo ships `.trae/hooks.json`).
2. **Run mode**: Settings > Hooks > Run mode = **Run locally automatically** (the hook writes `.osp/` state files; sandbox mode may block that).
3. Takes effect after restarting the session. Project rules (`.trae/rules/osp-core.md`) and the skill (`.trae/skills/`) load automatically.

## Usage

```
/osp-init     Initialize: .osp/ state directory + distilled git summary + directory-level module graph (mermaid) + honest receipt
/osp-status   Inspect anytime: three-line status (doing / just did / next) + mode + recent block previews
/osp-why      Explanation channel: ask for a restatement; explains reason codes and how to resolve blocks
/osp-arm      Switch enforcement: OBSERVING (default, record-only) ⇄ ARMED (machine-enforced)
/osp-doc      Scaffold durable project docs (Plan / ADR / Spec / PRD / TRD) from canonical templates, date-named
/osp-workflow Run a requirement or bug end-to-end: intent mining → docs → build → write-back; bootstraps .osp/plan.md (activates the evidence gate)
/osp-bootstrap Distill setup into .osp/bootstrap/contract.md — install/verify steps from README/manifests/CI; verifies really executed; failures → repair loop (budget 5 → BLOCKED)
/osp-graph    Import-graph decomposition (L0.5): AST imports → Louvain communities → PageRank hubs → mermaid + .dot with module purposes; agent/CI config dirs excluded (regenerable, gitignored)
/osp-board    Cross-session task pool (.osp/kanban.md, committed): add/move/list; a done move is hard-gated on the row's Spec criteria all checked
/osp-eval     Module evaluation (L0.5): MQ/TurboMQ on the recovered and reference partitions + MoJoFM distance; JSON reference preferred, directory fallback
```

**Recommended rhythm**: work in OBSERVING for a few rounds, check that the would_block previews in `/osp-status` match expectations, then switch to ARMED via `/osp-arm`.

## Block reason codes

| Code | Meaning |
|---|---|
| OSP_UNREQUESTED_HASH | The AI tried to add a hash/checksum you didn't ask for (defensive extra work) |
| OSP_DEPS_NEED_APPROVAL | The AI tried to edit a dependency manifest |
| OSP_OUT_OF_SCOPE | The AI tried to write outside the contract boundary |
| OSP_EVIDENCE_GATE | "Done" declared with unchecked completion criteria (bounced back by the Stop hook in ARMED) |

## Architecture (MVP = report Phase 0 + init L0)

The repo root holds the **canonical package source**; `.trae/` is the deployed instance for this repo's own dogfooding. A future `npx osp install` (BMAD-style installer) will generate host deployments from the root copies — the same single-source/multi-host model as [BMAD-METHOD](https://github.com/bmad-code-org/BMAD-METHOD).

```
rules/osp-core.md                    # canonical: always-on standing orders (advisory, word-budgeted)
skills/old-school-programming/       # canonical: the full old-school skill (When / How / What)
roles/                               # canonical: role cards (analyst / architect / engineer / reviewer) — read on demand per /osp-workflow stage
commands/                            # canonical: /osp-init /osp-status /osp-why /osp-arm /osp-doc /osp-workflow /osp-bootstrap /osp-graph /osp-eval
templates/                           # canonical: doc templates (Plan / ADR / Spec / PRD / TRD), word-budgeted
scripts/
├── osp_hook.py                      # hook single-entry dispatcher (OBSERVING→ARMED, reason codes, honest degradation)
├── osp_init.py                      # init L0: zero-dependency git distill + structure + mermaid + receipt
├── osp_bootstrap.py                 # bootstrap L0: extract → plan → verify → contract (.osp/bootstrap/)
├── osp_graph.py                     # graph L0.5: extract → Louvain → PageRank → mermaid/DOT (.osp/context/graphs/)
└── osp_eval.py                      # eval L0.5: MQ/TurboMQ + MoJoFM report (.osp/context/metrics/)
.trae/                               # deployed instance (dogfooding): hooks.json wiring + copies of the above
.osp/                                # runtime state (files are truth; state/ledger not committed)
└── context/                         # digest committed; graphs/ (import graph) + metrics/ (module evaluation) regenerable, gitignored
docs/                                # durable project docs: plans/ adr/ specs/ prd/ trd/ (+ README with the doc map)
evals/                               # executable policy cases + three-arm methodology + claim gate
```

Design sources: [docs/research/feasibility-study.md](docs/research/feasibility-study.md) (dual-thread cross-validated feasibility study) and [docs/intent/](docs/intent) (intent docs; repo.md is the verified edition).

## Evaluation

```
python evals/run_evals.py
```

Passing counts only prove the rules are correctly encoded; the three-arm methodology and claim gate for constraint effectiveness live in [evals/README.md](evals/README.md).

## Roadmap (see "Evolution path" in the feasibility study)

- **Phase 0 (this MVP)**: old-school SKILL + quality-gate HOOK + init L0 + evaluation
- **Phase 1**: document infrastructure — Plan / PRD / TRD / Spec / ADR mechanisms + canonical templates + `/osp-doc` scaffolding + size tiers (docs-first evolution path, per ADR 2026-10-22)
- **Phase 2**: user-to-development workflow, single-agent serial with role cards (analyst / architect / engineer / reviewer, read per stage; requirement line: intent mining → PRD → Spec; bug line: tests → red-green → write-back to ADR/Spec)
- **Phase 3 (bootstrap delivered 2026-10-22)**: Bootstrap contract under `.osp/bootstrap/` via `/osp-bootstrap`; L0.5 import-graph decomposition delivered 2026-10-23 via `/osp-graph` (TDD); L0.5 module evaluation (MQ/TurboMQ/MoJoFM) delivered 2026-10-23 via `/osp-eval` (TDD); init L1 (archex dependency-graph seam; WSL on Windows) still open
- **Phase 4 (kanban delivered 2026-10-23)**: file-based kanban via `/osp-board` — durable `.osp/kanban.md`, done moves gated on Spec criteria; Phase 5+: controlled multi-agent (workflow upgrades to parallel doc-line roles, kanban gains claiming/custody) → self-evolution flywheel → standalone panel
- **Distribution (when Phase 1 validates)**: npm package with an interactive installer (`npx osp install`) + the skills CLI channel (`npx skills add`) + Claude Code / Codex plugin marketplaces — four channels, one canonical source
