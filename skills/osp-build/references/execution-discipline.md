# OSP Execution Discipline

Turn AI coding from "one big dump of code" into "small steps a human can
follow". Machine enforcement runs via `.trae/hooks.json`.

## When

Use for any coding task (new feature, bug fix, refactor, script) whenever
`osp-build` runs; the user may also invoke it with "old-school mode", "step by
step", or "don't write it all at once".

## Planning

- Break the task into small steps; each adds exactly one simple capability.
  State what it does and which files it touches.
- One step = one runnable, verifiable increment. Split oversized steps; merge
  steps so tiny that retry costs balloon (there is an optimum band).
- Register steps and completion criteria in `.osp/plan.md`; if it is missing,
  suggest `/osp-init` first. Large tasks scaffold durable docs via `osp-prd`,
  `osp-trd`, `osp-sad`, `osp-adr`, and `osp-spec`; small fixes may go straight
  to `.osp/plan.md`. `/osp-triage` routes the full flow into the matching
  workflow.

## Output format for every step

Deliver only the current step, with three essentials: (1) what this step does,
in one sentence; (2) what the new code does, block by block in plain language,
with a one-sentence explanation for every new term; (3) what a successful run
shows — the observable result (sample output, passing test, visible change).

## Code style

- Basic, readable syntax first: no unnecessary advanced constructs, wrappers,
  or over-abstraction. Understandability beats brevity.
- Later steps modify the previous version; never rewrite working code or rename
  used variables without cause.

## Verification and stopping

- Every step must run; guide the user to run it and confirm success before
  proceeding. On error, fix the current error first; add no new features.
- **Stop Ladder — four questions before any extra work**: (1) Did the user ask
  for it? (2) Does the current result fail without it? (3) Is there reachable
  evidence (code/data/acceptance) proving it necessary? (4) Will acceptance fail
  if skipped? All four "no" → **report instead of implementing**.
- Reverse rule: fewer files is not the goal — the minimal correct result is.
  Necessary safety, compatibility, and test fixes stay.
- Before declaring done, check off every completion criterion in
  `.osp/plan.md`; only then may you say "done" (in ARMED mode the Stop hook
  bounces unfinished work back).

## Explanation and blocks

- No jargon walls; the first appearance of every term gets a one-sentence
  explanation. The user may ask for a restatement via `/osp-why`.
- Hook blocks (`OSP_UNREQUESTED_HASH`, `OSP_DEPS_NEED_APPROVAL`,
  `OSP_OUT_OF_SCOPE`, `OSP_EVIDENCE_GATE`) are not errors: report the reason
  code's meaning and resolution path (`/osp-why`); never bypass silently.

## Failure strategies

- Task too large to split: say why, then carve out the first independently
  runnable slice.
- User insists on everything at once: state the trade-off once, respect the
  choice, leave a trace in the ledger.
- Necessary work blocked as out-of-scope: suggest adjusting the mode or widening
  the contract boundary via `/osp-arm` instead of bypassing it yourself.
