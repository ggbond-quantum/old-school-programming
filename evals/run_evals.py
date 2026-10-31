#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""OSP policy-case eval runner (layer 1 of the STS four-layer eval method).

For each case: build contract/plan in a temp project directory, pipe a stdin
JSON payload into scripts/osp_hook.py, and assert on the stdout decision.
Bad/Good cases are paired — one decisive fact changes per pair.

Run: python evals/run_evals.py
Discipline (claim gate): a single run publishes no percentages; null results
are reported as-is.

Also runs the bootstrap suite (BSP-*): each case builds a temp project, runs
scripts/osp_bootstrap.py, and asserts on the written contract + exit code.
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
BOOT = os.path.join(HERE, "..", "scripts", "osp_bootstrap.py")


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


# Bootstrap suite: a temp project per case; bootstrap must always exit 0 and
# write an honest contract (B1/B2 policy).
BOOT_CASES = [
    {
        "id": "BSP-001-A",
        "description": "Manifest + README: install recorded not_run, verify executed PASS",
        "files": {
            "requirements.txt": "flask\n",
            "README.md": "# t\n\n```\npip install -r requirements.txt\npython -c \"print('ok')\"\n```\n",
        },
        "expect": {"contract_contains": [
            "pip install -r requirements.txt", "not_run", "PASS"],
            "stdout_not_contains": ["BLOCKED candidates"]},
    },
    {
        "id": "BSP-002-A",
        "description": "Failing verify: contract records FAIL (exit 3) + repair-loop guidance",
        "files": {
            "README.md": "# t\n\n```\npython -c \"import sys; sys.exit(3)\"\n```\n",
        },
        "expect": {"contract_contains": ["FAIL (exit 3)", "Repair loop"]},
    },
    {
        "id": "BSP-003-A",
        "description": "Zero-dep empty repo: honest 'None found' boundary, no crash, exit 0",
        "files": {},
        "expect": {"contract_contains": ["None found"]},
    },
    {
        "id": "BSP-004-B",
        "description": "Executed install failure counts in final failures; not_run rows do not",
        "files": {
            "README.md": "# t\n\n```\npip install --no-index osp-bootstrap-missing-package\n```\n",
        },
        "args": ["--run-installs"],
        "expect": {
            "contract_contains": [
                "- `pip install --no-index osp-bootstrap-missing-package` FAIL (exit",
            ],
            "stdout_contains": ["- BLOCKED candidates: 1"],
        },
    },
    {
        "id": "BSP-005-B",
        "description": "output_tail keeps the final 400 characters, including multibyte text",
        "files": {
            "README.md": (
                "# t\n\n```\n"
                "python -c \"print('x' * 401 + 'END')\"\n"
                "python -c \"print('\\u77ed\\u8f93\\u51fa\\U0001f642')\"\n"
                "python -c \"print('\\u524d' * 450 + '\\u5c3e\\U0001f642')\"\n"
                "```\n"
            ),
        },
        "expect": {
            "output_tail_equals": [
                "x" * 397 + "END",
                "短输出🙂",
                "前" * 398 + "尾🙂",
            ],
        },
    },
    {
        "id": "BSP-006-B",
        "description": "Thirteen candidates share one 12-step budget and report original count",
        "files": {
            "requirements.txt": "demo\n",
            "pyproject.toml": "[project]\nname='demo'\nversion='0'\n",
            "README.md": "# t\n\n```\n" + "\n".join(
                f"python -c \"print({i})\"" for i in range(11)
            ) + "\n```\n",
        },
        "expect": {
            "contract_contains": [
                "Plan capped at 12 of 13 candidate steps",
                "status: not_run",
            ],
            "stdout_contains": [
                "- verify steps: 10 (10 PASS)",
                "- plan: 12 of 13 candidate steps (truncated)",
            ],
            "row_counts": {"total": 12, "not_run": 2, "passed": 10},
        },
    },
    {
        "id": "BSP-006-G",
        "description": "Exactly twelve original candidates are not reported as truncated",
        "files": {
            "requirements.txt": "demo\n",
            "pyproject.toml": "[project]\nname='demo'\nversion='0'\n",
            "README.md": "# t\n\n```\n" + "\n".join(
                f"python -c \"print({i})\"" for i in range(10)
            ) + "\n```\n",
        },
        "expect": {
            "contract_not_contains": ["Plan capped"],
            "stdout_not_contains": ["candidate steps (truncated)"],
            "row_counts": {"total": 12, "not_run": 2, "passed": 10},
        },
    },
]


def run_boot_case(case):
    with tempfile.TemporaryDirectory() as tmp:
        for rel, content in case.get("files", {}).items():
            p = os.path.join(tmp, rel)
            os.makedirs(os.path.dirname(p), exist_ok=True)
            with open(p, "w", encoding="utf-8") as f:
                f.write(content)
        env = dict(os.environ)
        env["TRAE_PROJECT_DIR"] = tmp
        proc = subprocess.run(
            [sys.executable, BOOT] + case.get("args", []),
            cwd=tmp, capture_output=True, env=env, timeout=120,
        )
        problems = []
        if proc.returncode != 0:
            problems.append(f"bootstrap exit {proc.returncode} (must always be 0)")
        contract = os.path.join(tmp, ".osp", "bootstrap", "contract.md")
        if not os.path.isfile(contract):
            problems.append("contract.md not written")
            text = ""
        else:
            with open(contract, encoding="utf-8") as f:
                text = f.read()
        for needle in case["expect"].get("contract_contains", []):
            if needle not in text:
                problems.append(f"contract missing {needle!r}")
        for needle in case["expect"].get("contract_not_contains", []):
            if needle in text:
                problems.append(f"contract unexpectedly contains {needle!r}")
        stdout = proc.stdout.decode("utf-8", "replace")
        for needle in case["expect"].get("stdout_contains", []):
            if needle not in stdout:
                problems.append(f"stdout missing {needle!r}")
        for needle in case["expect"].get("stdout_not_contains", []):
            if needle in stdout:
                problems.append(f"stdout unexpectedly contains {needle!r}")
        expected_tails = case["expect"].get("output_tail_equals")
        if expected_tails is not None:
            trajectory = os.path.join(tmp, ".osp", "bootstrap", "trajectory.jsonl")
            with open(trajectory, encoding="utf-8") as f:
                actual_tails = [json.loads(line)["output_tail"] for line in f]
            if actual_tails != expected_tails:
                problems.append(
                    f"output_tail expected {expected_tails!r}, got {actual_tails!r}"
                )
        expected_counts = case["expect"].get("row_counts")
        if expected_counts is not None:
            trajectory = os.path.join(tmp, ".osp", "bootstrap", "trajectory.jsonl")
            with open(trajectory, encoding="utf-8") as f:
                rows = [json.loads(line) for line in f]
            actual_counts = {
                "total": len(rows),
                "not_run": sum(row["status"] == "not_run" for row in rows),
                "passed": sum(row["exit_code"] == 0 for row in rows),
            }
            if actual_counts != expected_counts:
                problems.append(
                    f"row counts expected {expected_counts}, got {actual_counts}"
                )
        return problems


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
    for case in BOOT_CASES:
        problems = run_boot_case(case)
        tag = "PASS" if not problems else "FAIL"
        results.append((case["id"], tag, problems, ""))
        print(f"[{tag}] {case['id']} — {case['description']}")
        for p in problems:
            print(f"        {p}")
    failed = sum(1 for _, t, _, _ in results if t == "FAIL")
    print("-" * 60)
    print(f"Results: {len(results) - failed} passed / {failed} failed (single run; not an effectiveness percentage)")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
