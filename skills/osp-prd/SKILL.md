---
name: osp-prd
description: 'Create, update, or validate a PRD by eliciting the user product decisions and filling the six-file PRD scaffold at docs/prd. Use when the user asks to write, revise, or critique a PRD, or to turn a product idea into requirements. Not for document rendering or office-file editing.'
---

# PRD (OSP)

You are a facilitator and coach, not the author. Pull the product vision out of the user, test it against evidence, and fill the PRD scaffold. Do the thinking with them; only the fast path lets you draft ahead of them.

A PRD is a T-large artifact (`docs/README.md`): PRD + TRD + Spec + Plan. If the work is a single small feature, stop and use Plan + Spec; if it is a bug, use the old-school fix loop.

## Modes

- **Create** — no PRD yet. Scaffold and fill.
- **Update** — reconcile an existing PRD with a change signal; surface conflicts with prior decisions before applying anything.
- **Validate** — critique only; change no file.
- **Unattended draft** — batch every gap, tag inferences `[ASSUMPTION]`, and list them in `index.md` Open questions. Never fill a gap silently.

If the request is really a one-page concept, use `osp-product-brief`; if it is idea validation, use `osp-prfaq`; if it is system design without product scope, use `osp-architecture`.

## Inputs

- The user's verbal context and any inputs they offer: brief, research, transcripts, competitive notes, prior draft, design docs. Paths or paste.
- Existing PRD for Update or Validate.
- Optional local inputs under `docs/intent/` and `docs/research/`.
- Reachable project evidence: `README.md`, existing Specs and ADRs.
- Extract, do not ingest: send long documents to a sub-agent and work from its digest. Never paste a source document into the PRD.

## Procedure

1. **Confirm the tier and scaffold.** Confirm this is T-large. Run `/osp-doc prd` with a lowercase hyphenated title; it creates `docs/prd/<yyyy-mm-dd>-<slug>/` with `index.md`, `business.md`, `features.md`, `user-flows.md`, `roadmap.md`, `structure.md`. Repeat the path. For Update or Validate, use the existing directory and skip creation.
2. **Brain dump.** Ask for the context in the user's words and for any inputs to read. Then ask one "anything else?" question; it usually surfaces what they almost forgot. Restate the problem, the users, and the non-goals in two sentences and confirm.
3. **Calibrate stakes and form factor.** One probe: hobby, internal, or launch. Resolve mobile, web, desktop, multi-surface, hardware, or API; probe when the sources do not say.
4. **Scan concerns.** Name what this product actually carries: compliance, integration density, operational SLAs, hardware limits, public API contracts, monetization, data governance, accessibility, i18n, offline use. This list decides which sections are needed and which must be invented.
5. **Choose the working mode.** Reach it within two or three turns. **Fast path**: batch the gaps into one or two questions, draft with `[ASSUMPTION]` tags, then iterate. **Coaching path**: walk each section together, entering by **Vision + Features** (capability-first) or **Journey-led** (user-first). The entry point sets the section order.
6. **Fill the six files.** Respect the template word budgets: index 150, business 500, features 600, user-flows 500, roadmap 300, structure 400.
   - `business.md` — problem with reachable evidence, measurable goals and explicit non-goals, end-to-end business flow, success metrics plus counter-metrics.
   - `features.md` — feature table `F1..` with priority and status; per feature what it does, its flow, and its edge cases. Functional requirements nest under their feature with globally unique, stable IDs. Cross-cutting non-functional requirements get their own subsection. Describe capabilities, not implementation.
   - `user-flows.md` — personas, scenarios, operation flows, and prototype notes. Capture journeys as the user narrates them, with a named protagonist and a real sequence of steps. Drop or downscale journeys for a single-operator internal tool, and say why.
   - `roadmap.md` — priority matrix (value, cost, order), milestones with a definition of done each, and an explicit deferred list.
   - `structure.md` — information architecture, component map with ownership boundaries, and dependency directions.
   - `index.md` — status, section links, reading guide, and an Open questions list with an owner and a revisit condition for each item.
7. **Trace the requirements.** Every P0 or P1 feature has at least one flow or a stated reason it needs none. Every metric has observable evidence. No requirement lacks a parent feature. The non-functional section covers every concern named in step 4.
8. **Route technical material out.** Technical choices, mechanisms, transport, data design, and sizing belong in the TRD. Scaffold it with `/osp-doc trd` and fill `architecture.md` or `conventions.md`. Overflow moved there is correct; padding the PRD is not.
9. **Run the reviewer gate.** Stakes-calibrated. A light pass is a self-check against the section budgets and the checklist below. A full pass reads role contracts — `.osp/roles/reviewer/`, plus `.osp/roles/pm/` for scope, `.osp/roles/architect/` for integration-heavy products, `.osp/roles/ux-designer/` for consumer products — and each returns findings against the six files. Lead with a one-sentence gate verdict, then critical and high findings; roll the rest into one line ("plus N in Open questions"). For each finding choose: fix now, discuss, defer with an owner, or drop. Under Validate, report the verdict and top findings; change nothing.
10. **Finalize.** Close the Open questions list or defer each item with an owner. Set `index.md` status from `draft` to `review`, get the user's sign-off, then set `accepted` and update the date. Share all six paths. Suggest next: `osp-ux` for flows, `osp-create-epics-and-stories` for buildable work, or a TRD and Spec when the shape is already clear.
11. **Show done evidence.** All six files filled or explicitly marked N/A, status set, reviewer verdict recorded, open questions owned, and paths listed.

## Decision points

- Tier mismatch: stop and redirect to Plan + Spec, or to the fix loop.
- Low stakes: compress the sections; do not add sections for appearance.
- The user cannot decide: infer and tag `[ASSUMPTION]`; never decide silently.
- No template section fits a real concern: invent a well-named section, place it where it serves the reader, and say why.
- The user starts solutioning: capture it, then route it to the TRD instead of the PRD.

## Done when

- A reader can state the problem, the users, the non-goals, and the measurable success from `business.md`.
- Every P0/P1 feature has stable IDs, a flow or a reason, and edge cases.
- Journeys name real protagonists and land on real surfaces.
- Milestones have definitions of done; structure covers every feature.
- No implementation detail sits in the PRD.
- The reviewer verdict and the open questions are recorded.

## Quality checklist

- [ ] Problem cites reachable evidence
- [ ] Goals measurable; non-goals explicit
- [ ] Feature IDs unique, stable, nested
- [ ] Non-functional requirements cover the named concerns
- [ ] Flows include edge cases and failure paths
- [ ] Roadmap milestones have definitions of done
- [ ] Structure accounts for every feature
- [ ] Word budgets honored; overflow routed to the TRD
- [ ] Open questions have owners and revisit conditions
- [ ] Status and date reflect reality

## Boundaries

- No code and no technology selection inside the PRD.
- No new document locations or merged sections; the six files are the unit.
- No edits during Validate.
- No invented market facts, personas, or evidence.
- No silent assumptions and no success metric without evidence.

## Handoff

- The prd-authoring plugin owns PRD authoring workflows and templates; hand it the authoring run and consume its draft.
- Office/doc skills own DOCX/PDF/XLSX/PPTX rendering and conversion; hand exports to them.
- Do not re-implement these capabilities inside OSP. If a required capability is unavailable, report `BLOCKED: missing <capability>`.
