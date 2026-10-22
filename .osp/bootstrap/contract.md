# Bootstrap contract (L0 distilled · 2026-10-22T22:56:05)

> Read this instead of rediscovering setup. Freshness evidence lives in
> trajectory.jsonl (one line per step). Regenerate:
> `python scripts/osp_bootstrap.py` (guided: /osp-bootstrap).

## Environment (observed)
- Repo: old-school-programming | Python 3.12.12 | platform win32

## Install steps
- None found — zero-dependency repo, or no known manifest detected (L0 boundary).

## Verify steps (executed)
1. `python evals/run_evals.py` — PASS (0.7s)
   output: [PASS] OSP-001-B — Bad: in ARMED, writing a file outside the contract boundary → deny OSP_OUT_OF_SCOPE
[PASS] OSP-001-G — Good: in ARMED, writing inside the contract boundary → pass (necessary work m

## Blocked / failed
- (none — all verify steps green)

## Honest boundary
L0 line-scan of README.md, known manifests, CI `run:` lines and Makefile
targets; multi-line CI steps and unknown files are not parsed. No AST, no
container isolation. Install commands are not auto-run by default. Evidence
for every status above is the recorded exit code in trajectory.jsonl.
