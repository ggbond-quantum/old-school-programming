#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""osp:bootstrap L0 — distill repo setup into a reusable contract.

Pattern: BootstrapAgent's four stages (extract -> plan -> verify -> repair),
adapted to a zero-dependency L0. Extracts evidence, plans steps, executes
verify commands (installs are recorded only unless --run-installs), and
writes .osp/bootstrap/contract.md + trajectory.jsonl. Always exits 0 (honest
degradation); the repair loop is agent-driven via /osp-init (bootstrap mode) (budget 5).

L0 honest boundary: line/regex scanning of README.md + known dependency
manifests + CI files + Makefile. No AST, no full YAML parsing, no container
isolation. Install commands are recorded but NOT auto-run (side-effectful);
verify commands ARE executed (whitelisted safe verbs only).
"""

import io
import json
import os
import re
import subprocess
import sys
import time
from datetime import datetime

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

MAX_STEPS = 12
VERIFY_TIMEOUT = 120  # seconds per verify command

# Known dependency manifests -> (description, install command). Presence of
# the file at repo root is the whole evidence; nothing is parsed.
INSTALLS = {
    "requirements.txt": ("Python deps (pip)", "pip install -r requirements.txt"),
    "pyproject.toml": ("Python project (pip editable)", "pip install -e ."),
    "setup.py": ("Python project (legacy)", "pip install -e ."),
    "package.json": ("Node deps (npm)", "npm install"),
    "Cargo.toml": ("Rust build", "cargo build"),
    "go.mod": ("Go modules", "go build ./..."),
    "pom.xml": ("Java (maven)", "mvn install"),
    "build.gradle": ("Java (gradle)", "gradle build"),
    "Gemfile": ("Ruby gems", "bundle install"),
    "composer.json": ("PHP deps (composer)", "composer install"),
}

# Install-looking commands (from README/CI). Deliberately narrow.
INSTALL_CMD = re.compile(
    r"^(pip3?|npm|yarn|pnpm|bundle|composer)\s+(install|i|add)\b"
    r"|^(cargo|go)\s+(install|get|mod)\b", re.IGNORECASE,
)

# Verify-looking commands: whitelisted safe verbs only. Anything else
# (curl | sh, rm, sudo, docker ...) is ignored, never executed.
VERIFY_CMD = re.compile(
    r"^(python3?|py|pytest|node|npm (run|test)|npx|cargo (test|build)|"
    r"go (test|build|vet)|make)\b", re.IGNORECASE,
)


def readme_commands(root):
    """Pull candidate shell commands out of fenced code blocks in README.md."""
    cmds = []
    path = os.path.join(root, "README.md")
    if not os.path.isfile(path):
        return cmds
    in_fence = False
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            stripped = line.strip()
            if stripped.startswith("```"):
                in_fence = not in_fence
                continue
            if not in_fence or not stripped or stripped.startswith("#"):
                continue
            if VERIFY_CMD.match(stripped) or INSTALL_CMD.match(stripped):
                cmds.append(stripped)
    return cmds


def manifest_installs(root):
    """Known dependency manifests found at repo root -> install steps."""
    found = []
    for name, (desc, cmd) in INSTALLS.items():
        if os.path.isfile(os.path.join(root, name)):
            found.append((desc, cmd, name))
    return found


def ci_commands(root):
    """Single-line `run:` commands from GitHub workflows (L0: no YAML parse)."""
    cmds = []
    wf = os.path.join(root, ".github", "workflows")
    if not os.path.isdir(wf):
        return cmds
    for name in sorted(os.listdir(wf)):
        if not name.endswith((".yml", ".yaml")):
            continue
        with open(os.path.join(wf, name), encoding="utf-8", errors="replace") as f:
            for line in f:
                m = re.match(r"\s*-?\s*run:\s*(\S.*)", line)
                if m:
                    cmd = m.group(1).strip()
                    if VERIFY_CMD.match(cmd) or INSTALL_CMD.match(cmd):
                        cmds.append(cmd)
    return cmds


def makefile_targets(root):
    """Makefile targets -> verify steps (make <target>)."""
    path = os.path.join(root, "Makefile")
    if not os.path.isfile(path):
        return []
    targets = []
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            m = re.match(r"^([A-Za-z_][\w-]*):", line)
            if m and m.group(1) not in targets:
                targets.append(m.group(1))
    return targets


def plan_steps(root):
    """Assemble the deduplicated install + verify plan from all evidence."""
    installs, verifies = [], []

    for desc, cmd, src in manifest_installs(root):
        installs.append({"cmd": cmd, "desc": desc, "src": src})
    seen = set()

    def add_install(cmd):
        if cmd not in seen:
            seen.add(cmd)
            installs.append({"cmd": cmd, "desc": "from commands", "src": "README/CI"})

    def add_verify(cmd):
        if cmd not in seen:
            seen.add(cmd)
            verifies.append({"cmd": cmd, "desc": "from commands", "src": "README/CI"})

    for cmd in readme_commands(root) + ci_commands(root):
        if INSTALL_CMD.match(cmd):
            add_install(cmd)
        else:
            add_verify(cmd)
    for t in makefile_targets(root):
        add_verify(f"make {t}")

    original_total = len(installs) + len(verifies)
    installs = installs[:MAX_STEPS]
    verifies = verifies[:max(0, MAX_STEPS - len(installs))]
    return installs, verifies, original_total


def run_step(root, cmd):
    """Execute one command and record the real outcome. Never raises."""
    started = time.time()
    try:
        proc = subprocess.run(cmd, shell=True, cwd=root, capture_output=True,
                              timeout=VERIFY_TIMEOUT)
        exit_code = proc.returncode
        tail = (proc.stdout + b"\n" + proc.stderr).decode("utf-8", "replace").strip()
    except subprocess.TimeoutExpired:
        exit_code = -1
        tail = f"timed out after {VERIFY_TIMEOUT}s"
    except Exception as e:
        exit_code = -2
        tail = f"not executed: {e}"
    return {"cmd": cmd, "exit_code": exit_code,
            "duration_s": round(time.time() - started, 1),
            "status": "PASS" if exit_code == 0 else f"FAIL (exit {exit_code})",
            "output_tail": tail[-400:]}


def write_outputs(root, repo, now, install_rows, verify_rows, original_total):
    """Write .osp/bootstrap/contract.md + trajectory.jsonl (files are truth)."""
    bdir = os.path.join(root, ".osp", "bootstrap")
    os.makedirs(bdir, exist_ok=True)

    py_ver = sys.version.split()[0]
    lines = [
        f"# Bootstrap contract (L0 distilled · {now})",
        "",
        "> Read this instead of rediscovering setup. Freshness evidence lives in",
        "> trajectory.jsonl (one line per step). Regenerate:",
        "> `python scripts/osp_bootstrap.py` (guided: /osp-init (bootstrap mode)).",
        "",
        "## Environment (observed)",
        f"- Repo: {repo} | Python {py_ver} | platform {sys.platform}",
        "",
        "## Install steps",
    ]
    if not install_rows:
        lines.append("- None found — zero-dependency repo, or no known manifest detected (L0 boundary).")
    for i, r in enumerate(install_rows, 1):
        lines.append(f"{i}. `{r['cmd']}`")
        if r["run"]:
            lines.append(f"   status: {r['status']} (--run-installs)")
        else:
            lines.append("   status: not_run — recorded only, side-effectful;"
                         " run manually or regenerate with --run-installs")
        if r["output_tail"]:
            lines.append(f"   output: {r['output_tail'][:200]}")
    lines.append("")
    lines.append("## Verify steps (executed)")
    if not verify_rows:
        lines.append("- None found — no verification signal in README/CI/Makefile."
                     " Define one (e.g. a test command) so the contract can prove the repo works.")
    for i, r in enumerate(verify_rows, 1):
        lines.append(f"{i}. `{r['cmd']}` — {r['status']} ({r['duration_s']}s)")
        if r["output_tail"]:
            lines.append(f"   output: {r['output_tail'][:200]}")
    failed = [r for r in install_rows + verify_rows if r["exit_code"] not in (0, None)]
    lines.append("")
    lines.append("## Blocked / failed")
    if not failed:
        lines.append("- (none — all verify steps green)")
    else:
        for r in failed:
            lines.append(f"- `{r['cmd']}` {r['status']}: {r['output_tail'][:200]}")
        lines.append("- Repair loop: /osp-init (bootstrap mode) — fix the cause, re-run;"
                     " budget 5 attempts, then escalate BLOCKED to the user.")
    lines.append("")
    lines.append("## Honest boundary")
    lines.append("L0 line-scan of README.md, known manifests, CI `run:` lines and Makefile")
    lines.append("targets; multi-line CI steps and unknown files are not parsed. No AST, no")
    lines.append("container isolation. Install commands are not auto-run by default. Evidence")
    lines.append("for every status above is the recorded exit code in trajectory.jsonl.")
    if original_total > MAX_STEPS:
        lines.append("")
        lines.append(f"(Plan capped at {MAX_STEPS} of {original_total} candidate steps; re-run after trimming.)")
    with open(os.path.join(bdir, "contract.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")

    with open(os.path.join(bdir, "trajectory.jsonl"), "a", encoding="utf-8") as f:
        for r in install_rows + verify_rows:
            rec = dict(r)
            rec.pop("run", None)
            rec["ts"] = now
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    return failed


def main():
    try:
        root = os.environ.get("TRAE_PROJECT_DIR") or os.getcwd()
        now = datetime.now().isoformat(timespec="seconds")
        run_installs = "--run-installs" in sys.argv
        installs, verifies, original_total = plan_steps(root)
        repo = os.path.basename(os.path.normpath(root))

        install_rows = []
        for s in installs:
            if run_installs:
                r = run_step(root, s["cmd"])
                r["run"] = True
            else:
                r = {"cmd": s["cmd"], "exit_code": None, "duration_s": None,
                     "status": "not_run", "output_tail": "", "run": False}
            install_rows.append(r)
        verify_rows = [run_step(root, s["cmd"]) for s in verifies]

        failed = write_outputs(root, repo, now, install_rows, verify_rows,
                               original_total)

        executed = sum(1 for r in install_rows if r["run"])
        print(f"Bootstrap contract written: .osp/bootstrap/contract.md ({repo})")
        print(f"- install steps: {len(install_rows)} "
              f"({executed} executed; recorded-only unless --run-installs)")
        passed = sum(1 for r in verify_rows if r["exit_code"] == 0)
        print(f"- verify steps: {len(verify_rows)} ({passed} PASS)")
        if original_total > MAX_STEPS:
            print(f"- plan: {len(install_rows) + len(verify_rows)} of {original_total} candidate steps (truncated)")
        if failed:
            print(f"- BLOCKED candidates: {len(failed)} — see contract.md;"
                  " repair via /osp-init (bootstrap mode) (budget 5)")
        print("- trajectory: .osp/bootstrap/trajectory.jsonl (append-only freshness evidence)")
    except Exception as e:
        # Honest degradation: bootstrap never breaks the agent flow
        print(f"bootstrap degraded: {e}")
    sys.exit(0)


if __name__ == "__main__":
    main()
