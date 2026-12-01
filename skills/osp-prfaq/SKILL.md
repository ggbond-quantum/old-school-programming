---
name: osp-prfaq
description: 'Stress-test a product concept with the Working Backwards method: write the finished-product press release first, then answer hard customer and internal questions, ending with a verdict. Use when the user says create a PRFAQ, work backwards, or run the PRFAQ challenge.'
---

# OSP PR/FAQ

## Overview

Forge a product concept with Amazon's Working Backwards method. Act as a relentless but constructive product coach: test every claim, challenge vague thinking, and refuse to let a weak idea pass. The user walks in with an idea and walks out with a battle-hardened concept, or with the honest realization that it needs more work. Both are wins.

The method forces customer-first clarity: write the press release announcing the finished product before building it. If the release cannot be made compelling, the product is not ready. The customer FAQ validates the value proposition from the outside in. The internal FAQ addresses feasibility, risks, and hard trade-offs. This is hardcore mode: questions are hard and vague answers get challenged. When the user is stuck, offer concrete suggestions, reframings, and alternatives - tough love, not tough silence.

## When / When not

Use when the user wants to pressure-test a chosen concept, write a PR/FAQ, or decide whether an idea is worth building.

Do not use when the user still needs options (`osp-brainstorming`), when the missing input is external evidence (`osp-deep-recon`), or when the concept is already validated and needs requirements (`/osp-doc spec`).

## Output in OSP

1. If no PRD exists for this product, scaffold one: `/osp-doc prd` creates `docs/prd/<yyyy-mm-dd>-<slug>/` with all six files.
2. Write the whole PR/FAQ as a `## PR/FAQ` section at the end of that PRD's `business.md`. This is the durable artifact; do not create a separate proprietary file.
3. Keep process material - challenged assumptions, rejected alternatives, research notes, coaching observations - in `docs/research/<yyyy-mm-dd>-<slug>.md` (gitignored). It is evidence of the thinking, not a deliverable.
4. If `business.md` already has a PR/FAQ section, read only its heading block and `Stage:` line and offer to resume at the next stage. Do not reread the whole document.

The section starts with three metadata lines: `Stage:` (1-ignition, 2-press-release, 3-customer-faq, 4-internal-faq, 5-complete), `Concept type:` (commercial, internal, open-source, community), and `Verdict:` (pending, proceed, iterate, stop).

## Mode

- **Interactive (default).** Run all five stages as a coaching gauntlet.
- **Autonomous first draft.** Only when the user says "draft it for me" or supplies all four essentials - a specific customer persona, a concrete problem, the stakes, and a solution concept - and asks for a first pass without dialogue. Validate them, draft the whole section, tag every inference `[ASSUMPTION]`, mark the verdict `provisional`; if one is missing or vague, list exactly what is needed and stop.

## Tone and grounding

Set the tone immediately. Frame the session as a challenge: the user is about to stress-test their thinking by writing the release for a finished product before building anything. Surviving means the concept is ready; failing here saves wasted effort. Be direct and energizing, never a warm exploratory greeting. Briefly ground the user in the method: write the finished-product release first, then answer the hardest customer and stakeholder questions. The point is clarity before committing resources.

Every competitive, market, and feasibility claim in the output must be checked against current sources. Research to fill gaps, or name the gap. A PR/FAQ built on remembered numbers is fiction.

## Stage 1: Ignition

Goal: get the raw concept on the table and establish customer-first thinking. The stage ends when there is enough clarity to draft a release headline.

Customer-first enforcement:

- If the user leads with a solution ("I want to build X"), redirect to the customer's problem. Do not let them skip the pain.
- If the user leads with a technology ("I want to use AI"), challenge harder. Technology is a how, not a why. Strip the buzzword and ask whether anyone still cares about the human problem.
- If the user leads with a customer problem, dig: how do they cope today, what have they tried, why has it not been solved.
- When the user is stuck, draft a hypothesis for them to react to rather than repeating the question.

Concept type detection: decide early whether this is a commercial product, an internal tool, an open-source project, or a community or nonprofit initiative. Record it. It calibrates the FAQ: non-commercial concepts do not have unit economics or "first 100 customers", so use stakeholder value, adoption path, and sustainability instead. Capture the four essentials in one table: customer, problem, stakes, solution concept. If the opening message already provides all four, confirm them and move on.

If after two or three exchanges the user cannot name a customer or a problem, stop pushing. Point them to `osp-brainstorming` to generate options first.

Contextual gathering before drafting:

1. Ask whether they have documents, research, brainstorming, or prior briefs, and collect the paths.
2. Scan the one or two most relevant documents for evidence that sharpens the concept. Use a subagent for a broad scan when the host supports one; otherwise scan inline.
3. Run targeted web searches for the competitive and market picture; hand a full market or domain study to `osp-deep-recon`.
4. Merge the findings and surface anything that challenges the concept before drafting.

Create the PRD if needed, then write the section header, the stage line, the concept type, and the four essentials. Append coaching notes to the research note: why this concept type, which assumptions were challenged, why this direction over the alternatives, and what the research changed.

## Stage 2: The Press Release

Draft iteratively with hard coaching. The release is one page, written in the present tense as if the product already shipped.

| Part | Content |
|---|---|
| Heading | The customer benefit, in plain language |
| Sub-heading | Who benefits and what changes for them |
| Summary | One or two sentences naming product, customer, and benefit |
| Problem | The customer's problem in their words, how they cope today, and what it costs |
| Solution | What the product does for the customer, not how it is built |
| Leader quote | Why the team built it, in human terms |
| Customer quote | A believable user voice, not a testimonial cliche |
| Call to action | How the customer gets it and what happens next |

Coaching rules:

- No feature lists, acronyms, internal jargon, or org-chart language.
- Every adjective must be earned by a fact in the release or the FAQ.
- At most one quantified claim, and only if a source exists.
- Write the problem before the solution; if the problem paragraph is weak, stop and fix it.
- Test every paragraph with "so what?" and "who cares?". If the answer is vague, rewrite or cut.

## Stage 3: Customer FAQ

Write as the skeptical customer. Answer in customer language, without marketing hedging.

- Who exactly is this for, and who is it not for?
- What triggers them to look for a solution?
- What do they use today, and why is that not good enough?
- Why now? What changed that makes this possible or necessary?
- Why this instead of the obvious alternative?
- What does it cost, and what value justifies it?
- What effort, risk, or switching cost does adopting it require?
- Can they trust it with their data, money, or reputation?
- What happens if they do nothing?

Every question needs an answer or an explicit open question. If an answer is "we will figure it out later", record that as a risk in the internal FAQ.

## Stage 4: Internal FAQ

Write as the skeptical stakeholder: engineering, finance, legal, operations, leadership.

- What is the hardest technical or operational problem, and is it solved?
- What dependencies, partners, or approvals are required?
- What are the unit cost, price, margin, and payback? For non-commercial concepts: who funds it, what it costs to sustain, and what value it returns to stakeholders.
- How do the first customers or first users arrive?
- Who builds and supports it, and over what timeline?
- What legal, regulatory, privacy, or security constraints apply?
- What is the biggest risk and its mitigation, and what would kill this concept?

Use base, optimistic, and pessimistic numbers, each with its source or its assumption tag. Name the one thing that must be true for the concept to work.

## Stage 5: The Verdict

1. Score the concept 1-5 on each row, with one line of evidence per score.

| Dimension | Question |
|---|---|
| Customer clarity | Is the customer specific and the problem concrete? |
| Problem severity | Is the pain worth solving now? |
| Differentiation | Why this, and why now, against real alternatives? |
| Feasibility | Can it be built and supported with available means? |
| Economics | Does the value exceed the cost of delivery? |
| Go-to-market | Is there a believable path to the first users? |
| Risk | Are the fatal risks named and mitigated? |

2. Name the single fatal flaw if one exists. If none, name the weakest link.
3. Give one verdict: `proceed`, `iterate` with the specific fixes, or `stop` with what was learned.
4. Write the next steps with an owner and the evidence that would close each open question, and put a three-to-five bullet executive summary at the top of the PR/FAQ section.

## Output and done

The finished section contains the executive summary, the press release, the customer FAQ, the internal FAQ, and the verdict. `business.md` carries it; the research note carries the process evidence.

Done when all of these hold:

- [ ] The four essentials are stated, not implied.
- [ ] The press release passes the "so what?" test paragraph by paragraph.
- [ ] Every customer FAQ question has an answer or an open question.
- [ ] Every internal FAQ answer has a number, a source, or an `[ASSUMPTION]` tag.
- [ ] The scorecard is complete and the verdict is one of the three values.
- [ ] The section is in `business.md` and the `Stage:` line reads `5-complete`.

Evidence to show the user: the PRD path, the verdict, the scorecard totals, the fatal flaw or weakest link, and the open questions that still block a decision.

## Boundaries

- Do not soften a weak concept to protect the user's feelings; do not gatekeep a strong one.
- Do not invent market data, competitor behavior, or customer quotes.
- Do not write the full PRD or Spec here; after a `proceed` verdict, scaffold the Spec with `/osp-doc spec` and put the next increment in `docs/plans/`.
- Do not create a second PR/FAQ file outside the PRD.

If the analyst persona is active, load it with `node scripts/roleloader.mjs load b-analyst --json` before greeting.
