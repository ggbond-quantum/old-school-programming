---
id: adr-2026-12-07-skill-surface-and-external-tool-boundary
type: adr
work_item: K84
status: accepted
supersedes: null
owner: architect
created: 2026-12-07
---

# ADR: Keep every skill independent; make capability routing mandatory

- Date: 2026-12-07
- Status: accepted (revised after client reviews; 2026-12-07)

## Context

The K84 full scan (`.osp/context/scans/K84-architecture-scan.md`) found 58
skills (57 `osp-*`), 12 roles, 22 scripts (about 6.6k lines), 47 templates, and
36 tests. Several rules are written more than once: the routing table, the
build / implement-spec / TDD rules, the document writeback set, the merging and
PR first pass, the framing categories, and the PRD discovery steps.

The client rejected two earlier drafts. Delegating OSP methods to external
skills is wrong because OSP already absorbed those methods; superpowers, the
Matt Pocock skills, and similar overlapping specs will be removed later and are
not dependencies. Merging OSP skills is also wrong: skills must stay
functionally independent, each with its own trigger and job. The slimming is
about duplicated wording, not a smaller skill count.

The actual problem is attention. A noisy skill surface can make the agent miss
useful MCPs and external tools, such as Serena. The client also requires that a
role's `[[menu]]` is a work-responsibility extension, not a whitelist that
prevents the role from using other tools. The capability layer must consider
MCPs, functionally non-overlapping plugins, and functionally non-overlapping
skills.

## Decision

1. **Keep every skill.** Do not merge or delete a skill in this decision. Each
   skill keeps a distinct function, trigger, and output. Remove only duplicated
   wording; every duplicated rule gets one owner, and the other skills reference
   it.
2. **Make capability routing mandatory.** At triage, before `.osp/plan.md` is
   written, read `.osp/capabilities.md`, match the task to the installed
   inventory by tool name and description, mark each `required` or `optional`,
   and record `capability`, `tool`, and `fallback` in `.osp/plan.md`. Re-check
   at `osp-workflow` stage 6. A missing required capability is `BLOCKED`; a
   missing optional capability records `none` and uses the OSP fallback. No new
   skill is added.
3. **Consider three capability sources.** MCPs, functionally non-overlapping
   plugins, and functionally non-overlapping skills are all valid. Default
   preference is MCP, then plugin, then skill, then an OSP fallback; overlap is
   judged by function, not by source type. A non-overlapping plugin or skill
   must not be ignored merely because it is not an MCP. An overlapping method
   spec is not a dependency and is not adopted.
4. **Role menus are extensions, not restrictions.** A `[[menu]]` entry surfaces
   a common responsibility and points at a skill or prompt. It does not limit
   the role: any role may use any capability from the installed inventory.
   Record this in `docs/CONTEXT.md`, the role preflight, and the README role
   section.
5. **Capability inventory, not a classifier.** `osp_capabilities.py` scans each
   detected agent's home and lists installed skills, plugins, and MCP servers
   by agent and kind, with names and descriptions. It does not classify items
   into domains and keeps no overlap list: the agent matches a task to an item
   by name and description. The compact `.osp/capabilities.md` shows per-agent
   counts, every MCP, and up to 20 plugins with descriptions; `--full` writes
   `.osp/capabilities-full.json` with every skill, plugin, and MCP. The JSON is
   a query target, not a reading target: the agent runs `--find` (optionally
   with `--agent` and `--kind`) and reads only the bounded matches. Serena
   needs no special row: it appears in the inventory when installed, and the
   OSP fallback remains file reads and grep.
6. **Dedup ownership.** The routing table lives in `osp-triage`; the TDD loop
   lives in `osp-tdd`; the build readiness and gate rules live in `osp-build`;
   the ticket graph lives in `osp-implement-spec`; the document writeback steps
   live in `osp-propagate`; the living-doc rules and template index live in
   `osp-doc`; the board columns live in `osp_board.py` and `osp-board`; the
   attention ticket schema lives in `osp-attention`; the framing round rules
   and Socratic categories live in `osp-grill`; the critique method bank lives
   in `osp-advanced-elicitation`; the divergent techniques live in
   `osp-brainstorming`; the PRD scaffold lives in `osp-prd`; product-brief
   discovery lives in `osp-product-brief`; the Working Backwards stages live in
   `osp-prfaq`; the SAD writer rule, spine, and NFR sweep live in
   `osp-architecture-design`; the glossary and bounded contexts live in
   `osp-domain-modeling`; the module/seam map lives in `osp-codebase-design`;
   the prototype branch and capture live in `osp-prototype`; the MVP greenfield
   route lives in `osp-mvp`, while the bootstrap SAD creation and the sole
   SAD/change-TRD writer rule live in `osp-architecture-design`; setup
   verification lives in `osp-bootstrap`; the managed agent-instruction block
   lives in `osp-project-context`; the review layers live in `osp-code-review`;
   the response protocol lives in `osp-receive-review`; the merge gate lives in
   `osp-merge`; the stage PR and AM first-pass checklist live in `osp-pr`; the
   writeback steps live in `osp-propagate` and reference the writer rule.
7. **Keep every gate, hook, state, and host-install path.** No server, console,
   or terminal CLI is added. No mass deletion.
8. **Execution order.** Capability routing first, because it directly addresses
   the attention problem; then the wording dedup; then hygiene.

## Component boundary map

```mermaid
flowchart LR
    Task[Work item] --> Gov[OSP governance]
    Gov --> Skills[Independent OSP skills]
    Skills --> Check[Mandatory capability check]
    Check -->|first| MCP[Installed MCP]
    Check -->|then| Plugin[Non-overlapping plugin]
    Check -->|then| Skill[Non-overlapping skill]
    Check -->|missing| Fallback[OSP fallback]
    MCP --> Evidence[OSP evidence and gates]
    Plugin --> Evidence
    Skill --> Evidence
    Fallback --> Evidence
    Menu[Role menu] -.->|extension, not a whitelist| Skills
    Overlap[Overlapping method specs] -.->|not a dependency; client may remove| Skills
```

The skill layer stays intact; the change is a routing check and a wording
cleanup. No change-level TRD is required because the decision changes skill
prose, routing, and the capability inventory, not a code module.

## Plain-language summary (mandatory, ≤ 150 words)

OSP will keep all its skills. The slimming is about wording, not deleting
skills: each rule gets one owner and the other skills point to it, so every
skill keeps a distinct job. The bigger problem is attention: the agent can miss
useful MCPs and external tools such as Serena. This decision makes a capability
check mandatory before planning. It considers MCPs first, then plugins and
skills that do not overlap OSP's methods, and records the chosen tool and
fallback. A role menu only suggests common tasks; it never limits which tools a
role may use. The cost is one short check per work item; the benefit is that the
agent sees and uses the right tools.

## Alternatives considered

- Delegate OSP methods to external skills (first draft) — rejected: OSP already
  absorbed those methods, the external specs will be removed, and delegation
  would create a dependency on them.
- Merge duplicate OSP skills (second draft) — rejected: skills must stay
  functionally independent; merging loses distinct triggers and jobs.
- Keep the surface and only add a tool list — rejected: the noise remains, and
  the agent can still overlook MCPs and external tools.
- Add a new `osp-tools` skill — rejected: it adds surface instead of reducing
  noise; the capability check belongs in triage, the workflow, and the role
  preflight.

## Consequences

- Positive: the skill surface stays stable; duplicated wording is removed; the
  agent gets an explicit capability check; role menus are clarified as
  extensions.
- Negative / costs: the inventory is machine-generated, so a stale file can
  mislead; overlap remains a judgment call; the check adds one short step to
  triage.
- Follow-ups: execute the revised plan at
  `docs/plans/2026-12-07-skill-surface-trim.md` with capability routing first;
  update SAD 03/05/09/12 and the decision log; add inventory tests for the
  per-agent lists, the compact plugin cap, and the full inventory.
