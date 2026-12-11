---
name: osp-bootstrap
description: 'Distill repo setup into a reusable bootstrap contract (.osp/bootstrap/contract.md) — extract install/verify steps from README, manifests and CI, execute verifies with real exit codes; failures enter an agent-driven repair loop (budget 5) before escalating BLOCKED.'
---

# OSP Bootstrap

Perform the following:

1. Run `python scripts/osp_bootstrap.py` (zero-dependency L0; always exits 0). Install steps are recorded only — never auto-run (side-effectful); verify steps ARE executed with the real exit code captured.
2. Read `.osp/bootstrap/contract.md`:
   - If all verify steps PASS: report the contract path, its freshness timestamp, and the one next action a future session can take from it. Done.
   - If the Blocked/failed section is non-empty: enter the repair loop.
3. Repair loop (trajectory-driven, budget 5 attempts):
   - For each failed step: read its output tail (evidence: trajectory.jsonl), fix the root cause in the repo — not the check — then re-run `python scripts/osp_bootstrap.py`.
   - Count each re-run as one attempt. After 5 failed attempts, STOP: report BLOCKED to the user with the failed steps and last output tails. Never work around, never mark done.
4. Honesty rules:
   - State the L0 boundary: line-scan of README / known manifests / CI `run:` lines / Makefile targets; no AST, no container isolation.
   - Never execute install commands yourself unless the user explicitly approves; mention `--run-installs` as the opt-in.
5. If `.osp/bootstrap/contract.md` already existed, treat this as a refresh: compare verify statuses against the previous contract and report what changed.

Keep the output compact — the contract file carries the details.
