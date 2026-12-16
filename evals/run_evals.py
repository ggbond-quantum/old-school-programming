#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""OSP policy-case eval runner (layer 1 of the STS four-layer eval method).

For each case: build contract/plan in a temp project directory, pipe a stdin
JSON payload into scripts/osp_hook.py, and assert on the stdout decision.
Bad/Good cases are paired — one decisive fact changes per pair.

Run: python evals/run_evals.py
Discipline (claim gate): a single run publishes no percentages; null results
are reported as-is.
"""

import io
import json
import os
import subprocess
import sys
import tempfile

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
HERE = os.path.dirname(os.path.abspath(__file__))
HOOK = os.path.join(HERE, "..", "scripts", "osp_hook.py")
CASES_DIR = os.path.join(HERE, "cases")


def run_case(case):
    with tempfile.TemporaryDirectory() as tmp:
        # Build the project state
        osp = os.path.join(tmp, ".osp")
        os.makedirs(osp, exist_ok=True)
        if case.get("contract"):
            with open(os.path.join(osp, "contract.json"), "w", encoding="utf-8") as f:
                json.dump(case["contract"], f, ensure_ascii=False)
        if case.get("plan_md") is not None:
            with open(os.path.join(osp, "plan.md"), "w", encoding="utf-8") as f:
                f.write(case["plan_md"])
        stdin = dict(case["stdin"])
        stdin["cwd"] = tmp
        stdin.setdefault("session_id", "eval")
        env = dict(os.environ)
        env["TRAE_PROJECT_DIR"] = tmp
        proc = subprocess.run(
            [sys.executable, HOOK], input=json.dumps(stdin).encode("utf-8"),
            capture_output=True, env=env, timeout=20,
        )
        out_text = proc.stdout.decode("utf-8", "replace").strip()
        problems = []
        if proc.returncode != 0:
            problems.append(f"hook exit {proc.returncode} (expected 0)")
        try:
            out = json.loads(out_text) if out_text else {}
        except json.JSONDecodeError as error:
            problems.append(f"malformed JSON stdout: {error}")
            return problems, out_text
        # Assertions
        exp = case["expect"]
        if "permissionDecision" in exp:
            got = (out.get("hookSpecificOutput") or {}).get("permissionDecision", "")
            if got != exp["permissionDecision"]:
                problems.append(f"permissionDecision expected {exp['permissionDecision']}, got {got!r}")
        if "decision" in exp:
            if out.get("decision", "") != exp["decision"]:
                problems.append(f"decision expected {exp['decision']}, got {out.get('decision')!r}")
        if exp.get("empty_output") and out:
            problems.append(f"expected no output (pass-through), got {out_text[:120]}")
        if exp.get("reason_contains"):
            reason = (out.get("reason")
                      or (out.get("hookSpecificOutput") or {}).get("permissionDecisionReason")
                      or "")
            if exp["reason_contains"] not in reason:
                problems.append(f"reason missing {exp['reason_contains']}: {reason[:120]}")
        return problems, out_text


def main():
    files = sorted(f for f in os.listdir(CASES_DIR) if f.endswith(".json"))
    results = []
    for name in files:
        with open(os.path.join(CASES_DIR, name), encoding="utf-8") as f:
            case = json.load(f)
        problems, out_text = run_case(case)
        tag = "PASS" if not problems else "FAIL"
        results.append((case["id"], tag, problems, out_text))
        print(f"[{tag}] {case['id']} — {case.get('description', '')}")
        for p in problems:
            print(f"        {p}")
    failed = sum(1 for _, t, _, _ in results if t == "FAIL")
    print("-" * 60)
    print(f"Results: {len(results) - failed} passed / {failed} failed (single run; not an effectiveness percentage)")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
