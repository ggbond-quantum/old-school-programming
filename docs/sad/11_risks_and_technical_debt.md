---
type: sad
version: 0.6.1
applies_to: 0.6.1
---

# 11 Risks and Technical Debt

> Up: [index.md](index.md) · Previous: [10 Quality requirements](10_quality_requirements.md) · Next: [12 Glossary](12_glossary.md)

## Risks

| # | Risk | Impact | Likelihood | Mitigation | Owner |
|---|---|---|---|---|---|
| R1 | **Router capability** — intake and the PM handoff are judgment-light, but a missed type or size still costs. | Wrong routing, missed one-way doors, attention waste. | Medium | Start with a mid-tier model; watch override and rework rates; tighten the triage rubric. | route lead / human |
| R2 | **Human discipline** — the human can bypass the route lead and talk to workers. | Protocol erosion; decisions outside the inbox. | Medium | Worker prompts forbid unmediated contact; all decisions still go to the inbox; the right path is easier than the bypass. | Human / route lead |
| R3 | **Orca coupling** — the CLI and event shapes will change. | Dispatch/merge adapters break; write-back gaps. | High | Files are the insulation layer; adapters are small and tested; when Orca is unavailable the agent reports the blocker and stops. | route lead / engineer |
| R4 | **Multiple machines** — the global ledger does not sync. | Two machines can double-book slots. | Medium | Machine-local ledger; manual reconciliation short term; redesign later. | route lead |
| R5 | **Role count** — seven active roles after the 2026-12-17 removal of `ui-designer`. | Unused roles, stale skills, confusion. | Low | Review usage after three months; retire rarely used roles by frequency. | Human / builder |
| R6 | **Slot count 3 may be too low** (or too high). | Overload or underuse of human attention. | Medium | Run two weeks; adjust with touch data, not intuition. | Human / route lead |
| R7 | **SAD drift** — the SAD stops matching the code and decisions. | The onboarding entry becomes misleading; decisions look arbitrary. | High | Update SAD views at write-back; decision log is the source; release `osp_sad_check.py`; reviewer checks consistency. | Architect / reviewer |
| R8 | **Link rot during the TRD migration** — old links point at moved chapters. | Broken navigation for maintainers. | High on migration; low after | Reference scan before archiving; retarget links to SAD views or the archive redirect; docs index rebuild. | Engineer |
| R9 | **Migration loses nuance** — a TRD table or rule is dropped. | Silent behavioral difference; future decisions miss context. | Medium | Migration map and content checklist; side-by-side review; keep the archive. | Architect / reviewer |
| R10 | **Concurrent sessions edit the same docs.** | Conflicting writes; partial migration. | Medium | One writer per file; SAD migration is one coherent change; locks and small commits. | route lead |
| R11 | **Gate-bypass heuristic is not proof.** | A real bypass may be missed, or a false alarm may waste attention. | Medium | Confirm with human audit; record confirmed bypasses; two confirmed bypasses freeze merges. | route lead |
| R12 | **Windows-first assumptions.** | Scripts or hooks fail on macOS/Linux. | Medium | Prefer `pathlib` and standard library; PowerShell 5 compatibility in commands; test on CI. | Engineer |
| R13 | **Docs index is a derived, gitignored cache.** | A stale local index misleads the watchdog. | Medium | Rebuild after doc changes; watchdog checks drift; the document always wins. | route lead |
| R14 | **SAD is not a primary doc.** | A work item may try to close on SAD text alone. | Low | The done gate is type-aware; the SAD is not in `primary_doc`. | route lead / reviewer |

## Technical debt

| # | Debt | Why it exists | Control / exit |
|---|---|---|---|
| D1 | Legacy PRD/TRD corpus (2026-10-22, 2026-10-27) documents the retired runtime. | Historical records; rewriting them would lose evidence. | Marked historical; `docs/README` explains the retirement; not maintained. |
| D2 | `.osp/roles.db` was removed (K81). | The runtime was removed; migration was not worth it. | Resolved: client decided removal in K81; the durable audit trail lives in tracked worklogs and specs. |
| D3 | Legacy worklog lines lack `item` / `session_ref`. | Append-only history, never rewritten. | Readers tolerate missing fields; new lines carry both. |
| D4 | Docs index and state are gitignored derived files. | Avoid committing machine-local queues. | Rebuildable; watchdog checks; documents win. |
| D5 | Gate-bypass detection compares commit count with archived requests. | A full cryptographic audit is overkill for a single-user repo. | Heuristic plus human confirmation; two confirmed bypasses freeze merges. |
| D6 | Some process skills still describe the retired directory-form TRD. | The workflow evolved faster than every skill description. | The document-type skills and the `doc-system` contract are authoritative; update a skill when its path is exercised. |
| D7 | No generated DFD, PDF, or DOCX pipeline. | Content first; export adds tooling and drift. | `views/data-and-state.md` is the extension point; a future view may add Mermaid or DFD assets. |
| D8 | No cross-machine sync. | The single-user model is the current scope. | Machine-local ledger; manual reconciliation; redesign later if needed. |
| D9 | The plugin package is a generated, gitignored tree. | Local install convenience; no need to version the artifact. | Rebuild from source with `scripts/osp_package.py`; manifests derive from `version.py`. |
| D10 | The SAD has no CI link checker yet. | The reference scan is a release step, not an automated gate. | Run the scan before archiving or releasing; add a script if link rot recurs. |

## Controls that keep the risks bounded

- **Decision log:** the latest accepted decision wins; ADRs supersede rather
  than rewrite.
- **SAD check:** one `type: sad`, one `version`/`applies_to`, matching the
  software version.
- **Docs index:** deterministic rebuild; drift is visible.
- **Watchdog:** gate, index, front-matter, board, attention, bypass, and worktree
  health; circuit breakers stop dispatch when the process is unsafe.
- **Two-gate model:** evidence and value are separate; no self-awarded done.
- **Archive, don't delete:** the old TRD remains readable at
  `docs/trd/archive/2026-12-02-super-agent-workflow/`, with a redirect README.

## Open questions

1. How much of the SAD can be generated from code and front-matter without
   turning it into a second source of truth?
2. Should the SAD check also run in the watchdog's full checkpoint, or remain a
   release-only check?
3. When should `views/gates.md` and `views/attention.md` split out of the runtime
   view?
4. Does the project need a formal DFD, or is the Mermaid data/state view enough?
5. How should the global attention ledger reconcile across machines if the
   single-user assumption changes?
