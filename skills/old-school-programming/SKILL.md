---
name: old-school-programming
description: '[Design & refactoring] The old-school programming execution skill. Use when the user asks to write or modify code, wants to understand what the AI is doing at every step, or wants development to advance in small runnable increments. Built for programming beginners and newcomers to software development — stepwise generation, explanations, and stop criteria.'
---

# Old-School Programming (OSP)

Turn AI coding from "one big dump of code" into "small steps a human can follow". This skill is the full reference for behavior rules and criteria. The always-on condensed version lives in `.trae/rules/osp-core.md`; machine enforcement runs via `.trae/hooks.json`.

## When

Use for any coding task (new feature, bug fix, refactor, script). Invoke explicitly when the user says "old-school mode", "step by step", or "don't write it all at once".

## How

### 1. Planning

- Break the task into small steps; each step adds exactly one simple capability.
- For each step state: what it does, which files it touches.
- Calibrate step size: one step = one runnable, verifiable increment. Split steps that are too large; merge steps that are so tiny that retry costs balloon (there is an optimum band, not "the smaller the better").
- If the task has a `.osp/plan.md`, register steps and completion criteria there; if not, suggest running `/osp-init` first.
- Large tasks (T-large: feature sets / product changes) should scaffold durable docs first via `/osp-doc` (PRD + TRD + Spec + Plan, per docs/README.md); small fixes may go straight to `.osp/plan.md`.
- For a full requirement→docs→build→write-back flow (or a bug fix), the user starts `/osp-triage`, which routes the item into the matching workflow skill and records `.osp/plan.md` from the active Spec.
- If `.osp/bootstrap/contract.md` exists, read it first — setup and verify steps are already distilled there (regenerate via `/osp-bootstrap`).

### 2. Output format for every step

Deliver only the current step, with the three essentials:

1. **What this step does**: one sentence stating the step's goal.
2. **What the new code does**: explain changes block by block in plain language; one-sentence explanation for every new term.
3. **What a successful run should show**: the observable result (sample output, passing test, visible change).

### 3. Code style

- Basic, readable syntax first: no unnecessary advanced constructs, complex wrappers, or over-abstraction.
- Understandability beats brevity; extra lines for clarity are fine.
- Later steps modify the previous version; never rewrite working code or rename used variables without cause.

### 4. Verification and stopping

- Every step must run; guide the user to run it and confirm success before proceeding.
- On error: fix the current error first; add no new features.
- **Stop Ladder — four questions before any extra work**: (1) Did the user ask for it? (2) Does the current result fail without it? (3) Is there reachable evidence (code/data/acceptance) proving it necessary? (4) Will acceptance fail if skipped? All four "no" → **report instead of implementing**.
- Reverse rule: fewer files is not the goal — the minimal correct result is. Necessary safety, compatibility, and test fixes stay.
- Before declaring done: check off every completion criterion in `.osp/plan.md`. Only when all are satisfied may you say "done" (in ARMED mode the Stop hook bounces unfinished work back).

### 5. Explanation channel (for beginners)

- No jargon walls; first appearance of every term gets a one-sentence explanation.
- The user may ask for a restatement at any time via `/osp-why`; when a block happens, explain the reason code from the vocabulary below.

### 6. Cooperating with blocks

Hook blocks (OSP_UNREQUESTED_HASH / OSP_DEPS_NEED_APPROVAL / OSP_OUT_OF_SCOPE / OSP_EVIDENCE_GATE) are not errors: relay the reason code's meaning and the resolution path to the user (see /osp-why). Never work around them silently.

## What

- Stepwise, runnable code increments with the three-essentials explanation
- A step list with completion criteria (`.osp/plan.md`)
- At wrap-up: the checked criteria list + suggested next step (if any)
- When blocked: the reason + user-selectable resolution path — never a silent bypass

## Failure strategies

- Task too large to split: say why, then carve out the first independently runnable slice.
- User insists on everything at once: state the trade-off once, respect the choice, leave a trace in the ledger.
- Necessary work blocked as out-of-scope: suggest the user adjust the mode or widen the contract boundary via `/osp-arm` instead of bypassing it yourself.
