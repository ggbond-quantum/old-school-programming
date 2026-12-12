---
id: adr-2026-12-12-reregister-attention-and-watchdog
type: adr
work_item: K107
status: accepted
supersedes: null
owner: client
created: 2026-12-12
---

# ADR: Re-register osp-attention and osp-watchdog as skills

- Date: 2026-12-12
- Status: accepted (client decision)
- Reverses: [ADR 2026-12-11 skill-surface consolidation](2026-12-11-skill-surface-phase-consolidation.md) — decision 3, for `osp-attention` and `osp-watchdog` only. `osp-worklog` and `osp-extension` stay internal contracts.

## Context

- K103/K104 left 29 registered skills and four internal contracts
  (`attention`, `watchdog`, `worklog`, `extension`) under
  `skills/osp-workflow/`.
- Attention and watchdog are first-class super-agent duties: the router runs
  the watchdog at dispatch and checkpoints, and attention tickets drive every
  human decision. A path-only contract has no skill trigger and is invisible
  in the host's skill registry.
- The two contract documents are already complete skill bodies with frontmatter;
  re-registering them changes the surface, not the protocol.

## Decision

1. Register `osp-attention` and `osp-watchdog` as five-section skills under
   `Process & team`, with `references/osp-attention.md` and
   `references/osp-watchdog.md` as the authoritative bodies.
2. Move the two documents out of `skills/osp-workflow/`; keep `osp-worklog.md`
   and `osp-extension.md` there as internal contracts.
3. The registered surface goes from 29 to 31; update the AM role paths, the
   shared-contract README, SAD 05, the glossary, and the surface tests.
4. No protocol rule changes. The bodies move unchanged; only the YAML
   frontmatter is stripped from the references.

## Consequences

- Two more descriptions load in every session (about 75 words), in exchange for
  visible triggers and direct invocation of the two super-agent duties.
- K103's 29-skill count is historical; the current count is 31. The K103 ADR
  and Spec stay as the record of that decision.
- `worklog` and `extension` remain path-only contracts; the internal-contract
  term now covers exactly those two.
