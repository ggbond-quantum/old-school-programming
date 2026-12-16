# OSP Execution Discipline

Small steps a human can follow, not one big code dump. Enforcement:
`.trae/hooks.json` (`scripts/osp_hook.py`).

## When

Any `osp-build` coding task; also on "old-school mode", "step by step", or
"don't write it all at once".

## Planning

- Small steps, one simple capability each; state what it does and which files
  it touches. One step = one runnable, verifiable increment; split oversized
  steps, merge steps so tiny that retry costs balloon.
- Register steps and criteria in `.osp/plan.md` (missing → suggest
  `/osp-init`). Large tasks scaffold durable docs via `osp-prd`, `osp-trd`,
  `osp-sad`, `osp-adr`, `osp-spec`; `/osp-triage` routes the flow.

## Output format for every step

Deliver only the current step: (1) what it does, one sentence; (2) what the new
code does, block by block in plain language, one sentence per new term;
(3) what a successful run shows — sample output, passing test, visible change.

## Code style

- Basic, readable syntax; no unnecessary advanced constructs or
  over-abstraction; understandability beats brevity.
- Later steps modify the previous version; no rewriting working code or
  renaming used variables without cause.

## Verification and stopping

- Every step must run; confirm success before proceeding. On error, fix the
  current error first; add no features.
- **Stop Ladder — four questions before extra work**: Did the user ask? Does
  the result fail without it? Is there reachable evidence proving it
  necessary? Will acceptance fail if skipped? All four "no" → report instead
  of implementing.
- Fewer files is not the goal — the minimal correct result is; necessary
  safety, compatibility, and test fixes stay.
- Check off every completion criterion in `.osp/plan.md` before "done"; in
  ARMED mode the Stop hook bounces unfinished work back.

## Explanation and blocks

- No jargon walls; explain every term in one sentence on first appearance;
  `/osp-why` restates on request.
- Hook blocks (`OSP_UNREQUESTED_HASH`, `OSP_DEPS_NEED_APPROVAL`,
  `OSP_OUT_OF_SCOPE`, `OSP_EVIDENCE_GATE`) are not errors: report the reason
  code's meaning and resolution (`/osp-why`); never bypass silently.

## Failure strategies

- Too large to split: say why, carve out the first runnable slice.
- User insists on everything at once: state the trade-off once, respect the
  choice, leave a ledger trace.
- Necessary work blocked as out-of-scope: widen via `/osp-arm`, never bypass.