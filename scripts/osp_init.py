#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""osp:init L0 fallback implementation — zero dependencies, always runs.

Outputs (written under .osp/):
- context/git-summary.md    distilled git history (latest 20 commits)
- context/architecture.md   directory-level structure + mermaid structure map
                            (honest boundary: no dependency analysis)
- context/receipt.json      analysis receipt (freshness / scope / omissions / next)
- contract.json             enforcement contract (defaults to OBSERVING)
- state.md                  three-line status, initial values
- ledger.jsonl             event ledger (empty file)
- kanban.md                 cross-session task pool (created only when missing;
                            an existing board is never overwritten)

The L1 enhancement layer (archex: AST dependency graph / blast radius /
context bundles) is a separate, optional integration; when absent we degrade
silently to this L0 — init never fails because a tool is missing.
"""

import io
import json
import os
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path

SKIP_DIRS = {".git", ".osp", "node_modules", "__pycache__", ".venv", "venv",
             "dist", "build", ".idea", ".vscode", "target", ".pytest_cache"}
MAX_DIRS = 30

DEFAULT_CONTRACT = {
    "mode": "OBSERVING",
    "files_scope": None,
    "deps": "ask",
    "hash": "ask",
    "_note": "mode: OBSERVING record-only / ARMED machine-enforced; files_scope: null=unrestricted or whitelist; deps/hash: ask=confirm-first allow=pass-through. Modify via /osp-arm.",
}


def git_summary(root):
    """Distill git history: store conclusions + pointers, never full logs."""
    try:
        out = subprocess.run(
            ["git", "log", "-n", "20", "--pretty=format:%h|%ad|%s", "--date=short"],
            cwd=root, capture_output=True, timeout=15,
        )
        if out.returncode != 0:
            return None, 0
        text = out.stdout.decode("utf-8", "replace").strip()
        if not text:
            return None, 0
        rows = [l.split("|", 2) for l in text.splitlines() if l.count("|") >= 2]
        total = subprocess.run(["git", "rev-list", "--count", "HEAD"],
                               cwd=root, capture_output=True, timeout=10)
        total_n = int(total.stdout.decode("utf-8", "replace").strip() or 0)
        lines = ["# git history digest (latest 20; use git log for the full history)", ""]
        for h, d, s in rows:
            lines.append(f"- `{h}` ({d}) {s[:80]}")
        lines.append("")
        lines.append(f"> Total commits: {total_n}. This file is a pointer-style digest; it does not replace git itself.")
        return "\n".join(lines), total_n
    except Exception:
        return None, 0


def scan_structure(root):
    """Two-level directory scan. Returns [(dir_path, [files])] with each
    directory's entry list as reachable evidence."""
    entries = []
    for name in sorted(os.listdir(root)):
        p = os.path.join(root, name)
        if not os.path.isdir(p) or name in SKIP_DIRS:
            continue
        files = []
        for sub in sorted(os.listdir(p)):
            sp = os.path.join(p, sub)
            if os.path.isfile(sp):
                files.append(sub)
            elif os.path.isdir(sp) and sub not in SKIP_DIRS:
                files.append(sub + "/")
        entries.append((name, files))
    root_files = [f for f in sorted(os.listdir(root))
                  if os.path.isfile(os.path.join(root, f))]
    return entries, root_files


def mermaid_graph(repo_name, entries):
    """Directory-level structure map. Node labels carry entry counts — the
    reachable evidence for each claim is the path itself.

    Labels containing parentheses/dots must be double-quoted or mermaid
    fails to parse; directory names are sanitized into legal IDs
    (digit-leading names get an n_ prefix).
    """
    root_label = repo_name.replace('"', "#quot;")
    lines = ["graph TD", f'  ROOT["{root_label}"]']
    used = {"ROOT"}
    for name, files in entries[:MAX_DIRS]:
        safe = re.sub(r"[^\w]", "_", name)
        if safe[0].isdigit():
            safe = "n" + safe
        base = safe
        suffix = 2
        while safe in used:
            safe = f"{base}{suffix}"
            suffix += 1
        used.add(safe)
        n = len(files)
        label = name.replace('"', "#quot;")
        lines.append(f'  ROOT --> {safe}["{label} ({n} items)"]')
    return "\n".join(lines)


def main():
    root = os.environ.get("TRAE_PROJECT_DIR") or os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd()
    osp = os.path.join(root, ".osp")
    os.makedirs(os.path.join(osp, "context"), exist_ok=True)

    repo_name = os.path.basename(os.path.normpath(root))
    now = datetime.now().isoformat(timespec="seconds")

    # 1. git digest
    git_md, total_commits = git_summary(root)
    if git_md:
        with open(os.path.join(osp, "context", "git-summary.md"), "w", encoding="utf-8") as f:
            f.write(git_md)

    # 2. structure scan + mermaid
    entries, root_files = scan_structure(root)
    arch_lines = [
        f"# Project architecture (L0 structural analysis · {now})",
        "",
        "> Honest boundary: this graph is **directory-level file structure**; no "
        "dependency/import analysis was performed (L0). Each node's evidence is the "
        "entry list under its path. For an import-level graph, use the external "
        "TopoCodology CLI (`topo graph --root .`).",
        "",
        "```mermaid",
        mermaid_graph(repo_name, entries),
        "```",
        "",
        "## Directory details (evidence inventory)",
        "",
        f"- Root files ({len(root_files)}): " + ", ".join(root_files[:20]) + ("…" if len(root_files) > 20 else ""),
    ]
    for name, files in entries[:MAX_DIRS]:
        arch_lines.append((f"- `{name}/` ({len(files)} entries): "
                           + ", ".join(files[:12])
                           + ("…" if len(files) > 12 else "")).rstrip())
    with open(os.path.join(osp, "context", "architecture.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(arch_lines) + "\n")

    # 3. Receipt (freshness / scope / omissions / next)
    scanned = sum(len(files) for _, files in entries) + len(root_files)
    receipt = {
        "generator": "osp-init L0",
        "timestamp": now,
        "repo": repo_name,
        "files_scanned": scanned,
        "dirs": len(entries),
        "git_commits_total": total_commits,
        "dependency_analysis": "not_performed",
        "dependency_analysis_reason": "L0 structural analysis has no import/dependency graph",
        "skipped_dirs": sorted(SKIP_DIRS),
        "recommended_next_action": "Use the external TopoCodology CLI for an import-level graph (optional)",
    }
    with open(os.path.join(osp, "context", "receipt.json"), "w", encoding="utf-8") as f:
        json.dump(receipt, f, ensure_ascii=False, indent=2)

    # 4. Contract + state + ledger (idempotent: existing contract is never overwritten)
    contract_path = os.path.join(osp, "contract.json")
    if not os.path.exists(contract_path):
        with open(contract_path, "w", encoding="utf-8") as f:
            json.dump(DEFAULT_CONTRACT, f, ensure_ascii=False, indent=2)
    with open(contract_path, encoding="utf-8") as f:
        effective_mode = json.load(f).get("mode", DEFAULT_CONTRACT["mode"])
    state_path = os.path.join(osp, "state.md")
    if not os.path.exists(state_path):
        with open(state_path, "w", encoding="utf-8") as f:
            f.write("# OSP state (machine-maintained; do not edit by hand; view via /osp-status)\n\n"
                    "| Current task | (not set) |\n| Last action | - |\n| Next step | (pending) |\n| Steps | 0 |\n| Enforcement | OBSERVING |\n| Health | (pending) |\n")
    ledger = os.path.join(osp, "ledger.jsonl")
    if not os.path.exists(ledger):
        open(ledger, "a", encoding="utf-8").close()

    # 5. Kanban board (write the canonical empty board only when missing;
    #    an existing board is never overwritten or re-rendered)
    board_note = "existing (rows preserved)"
    try:
        try:
            from scripts import osp_board
        except ImportError:
            import osp_board
        if not os.path.exists(osp_board.board_path(root)):
            osp_board.save(root, [])
            board_note = "created (canonical empty board)"
    except Exception as exc:
        board_note = "skipped (warning above)"
        print(f"- board warning: {exc}")

    # 6. Capability handoff table (native skills / plugins / MCP / CLIs)
    capability_data = None
    try:
        try:
            from scripts import osp_capabilities
        except ImportError:
            import osp_capabilities
        capability_data = osp_capabilities.scan(root, Path.home())
        capability_path = osp_capabilities.write(
            root, Path.home(), result=capability_data
        )
    except Exception as exc:
        capability_path = None
        print(f"- capability scan warning: {exc}")

    # stdout digest (relayed by the /osp-init command)
    print(f"OSP L0 initialization complete: {repo_name}")
    print(f"- Scanned {scanned} files across {len(entries)} directories (skipped: {', '.join(sorted(SKIP_DIRS)[:6])}…)")
    print(f"- git history: {total_commits} commits; latest 20 distilled into .osp/context/git-summary.md")
    print("- Structure map (directory-level): .osp/context/architecture.md (mermaid previewable)")
    print("- Receipt: .osp/context/receipt.json (dependency analysis = not performed, L0 honest boundary)")
    print(f"- Enforcement mode: {effective_mode} (switch via /osp-arm)")
    print("- Three-line status: .osp/state.md | ledger: .osp/ledger.jsonl")
    print(f"- Kanban: .osp/kanban.md — {board_note}; created only when missing, existing rows preserved")
    if capability_data is not None and capability_path is not None:
        print(f"- Capability handoff: {capability_path}")
        print(
            f"  skills: project {len(capability_data['project_skills'])}, "
            f"user {len(capability_data['user_skills'])}, "
            f"builtin {len(capability_data['builtin_skills'])}, "
            f"plugin {len(capability_data['plugin_skills'])}; "
            f"plugins: {len(capability_data['plugins'])}; "
            f"MCP servers: {len(capability_data['mcp_servers'])}; "
            f"CLIs: {len(capability_data['clis'])}"
        )
        missing = capability_data["missing"] or ["none"]
        print("  missing domains: " + ", ".join(missing))


if __name__ == "__main__":
    try:
        sys.stdout = io.TextIOWrapper(
            sys.stdout.buffer, encoding="utf-8", errors="replace"
        )
    except Exception:
        pass
    main()
