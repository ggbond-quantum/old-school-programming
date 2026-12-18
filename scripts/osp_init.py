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
- capabilities.md           compact per-agent capability inventory
- capabilities-full.json    full inventory behind `--find` queries
- config.json               project identity (version / osp_root / project_id)
- roles/<id>/worklog.jsonl  empty worklog for every bundled role package
                            (tracked: the board and worklogs sync in git)

Outside .osp/ the only touched file is the project-root .gitignore: exactly one
managed block (`>> OSP Plugin` … `<< OSP Plugin`) is provisioned idempotently —
created when missing, migrated from the legacy per-file list or the superseded
whole-directory block, and left byte-identical when already present. The block
ignores `.osp/*` and re-includes the board, the session plan, and the role
worklogs, so those stay tracked and sync while the rest of the state stays
machine-local.
User-authored lines are never modified, reordered, or deleted.

The L1 enhancement layer (archex: AST dependency graph / blast radius /
context bundles) is a separate, optional integration; when absent we degrade
silently to this L0 — init never fails because a tool is missing.

The only hard failure is an `.osp` path that is unsafe (a symlink or a regular
file) or cannot be created at all. A malformed contract is preserved and
reported, never overwritten.
"""

import argparse
import io
import json
import os
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path

try:
    from scripts.version import VERSION
except ImportError:
    try:
        from version import VERSION
    except ImportError:
        VERSION = "0.0.0"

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

# The project-root .gitignore carries exactly one managed block. `.osp/*`
# keeps the runtime state machine-local while the board, the session plan, and
# the role worklogs stay tracked: git cannot re-include a file whose parent
# directory is excluded, so the directory itself is not excluded.
GITIGNORE_BLOCK = (
    ">> OSP Plugin",
    ".osp/*",
    "!.osp/kanban.md",
    "!.osp/plan.md",
    "!.osp/roles/",
    ".osp/roles/*/worklog.lock",
    "<< OSP Plugin",
)
# The pre-fix 0.7.0 build wrote this three-line block; init upgrades it so the
# worklogs are tracked again.
GITIGNORE_V2_BLOCK = (">> OSP Plugin", ".osp/", "<< OSP Plugin")
# A standalone `.osp/` line anywhere in the file excludes the whole directory
# and defeats the re-inclusions; init reports it and never edits that line.
GITIGNORE_CONFLICT = ".osp/"
# Previous releases provisioned this per-file list. Init migrates the
# contiguous machine-written block to GITIGNORE_BLOCK and leaves any other
# line alone; the list is kept for that migration only.
LEGACY_GITIGNORE_HEADER = "# OSP volatile state (managed by osp-init)"
LEGACY_GITIGNORE_LINES = (
    ".osp/state.md",
    ".osp/ledger.jsonl",
    ".osp/plan.md",
    ".osp/context/graphs/",
    ".osp/context/metrics/",
    ".osp/capabilities.md",
    ".osp/capabilities-full.json",
    ".osp/inbox.jsonl",
    ".osp/inbox.archive.jsonl",
    ".osp/triggers.jsonl",
    ".osp/triggers.lock",
    ".osp/docs/index.jsonl",
    ".osp/failures.jsonl",
    ".osp/attention.jsonl",
    ".osp/attention.lock",
    ".osp/roles/**/worklog.lock",
    ".osp/kanban.lock",
    ".osp/commit-history/",
    ".osp/migrations/",
    ".osp/config.json",
    ".osp/install.json",
)

STATE_TEXT = (
    "# OSP state (machine-maintained; do not edit by hand; view via /osp-status)\n\n"
    "| Current task | (not set) |\n"
    "| Last action | - |\n"
    "| Next step | (pending) |\n"
    "| Steps | 0 |\n"
    "| Enforcement | OBSERVING |\n"
    "| Health | (pending) |\n"
)


def git_state(root):
    """Return (is_repository, commit_count); never raises."""
    is_repo = False
    try:
        proc = subprocess.run(
            ["git", "rev-parse", "--is-inside-work-tree"],
            cwd=root, capture_output=True, timeout=10,
        )
        is_repo = (proc.returncode == 0
                   and proc.stdout.decode("utf-8", "replace").strip() == "true")
    except Exception:
        is_repo = False
    commits = 0
    if is_repo:
        try:
            proc = subprocess.run(
                ["git", "rev-list", "--count", "HEAD"],
                cwd=root, capture_output=True, timeout=10,
            )
            if proc.returncode == 0:
                commits = int(proc.stdout.decode("utf-8", "replace").strip() or 0)
        except Exception:
            commits = 0
    return is_repo, commits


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
        rows = [line.split("|", 2) for line in text.splitlines()
                if line.count("|") >= 2]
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


def _strip_legacy_gitignore_block(lines):
    """Remove the contiguous legacy managed block; return (lines, removed)."""
    try:
        start = lines.index(LEGACY_GITIGNORE_HEADER)
    except ValueError:
        return lines, False
    end = start + 1
    while end < len(lines) and lines[end].strip() in LEGACY_GITIGNORE_LINES:
        end += 1
    if end == start + 1:
        return lines, False
    return lines[:start] + lines[end:], True


def _has_gitignore_block(lines):
    size = len(GITIGNORE_BLOCK)
    block = list(GITIGNORE_BLOCK)
    return any(lines[index:index + size] == block
               for index in range(len(lines) - size + 1))


def _replace_gitignore_block(lines, old_block):
    """Replace an exact earlier version of the managed block in place."""
    old = list(old_block)
    size = len(old)
    for index in range(len(lines) - size + 1):
        if lines[index:index + size] == old:
            return lines[:index] + list(GITIGNORE_BLOCK) + lines[index + size:], True
    return lines, False


def stale_osp_ignore_line(lines):
    """Line number of a standalone `.osp/` line, or None.

    Such a line excludes the whole directory, which makes the worklog
    re-inclusions impossible. Init reports it instead of editing a user line.
    """
    for index, line in enumerate(lines):
        if line.strip() in (GITIGNORE_CONFLICT, GITIGNORE_CONFLICT.rstrip("/")):
            return index + 1
    return None


def provision_gitignore(path):
    """Write the single managed block; return (status, stale_line).

    status is created / updated / unchanged. An existing file keeps every user
    line; only the managed block is added, or an earlier version of it (the
    legacy per-file list or the whole-directory block) is replaced. A file
    that already carries the current block is not written at all.
    """
    if not os.path.exists(path):
        with open(path, "w", encoding="utf-8", newline="") as handle:
            handle.write("\n".join(GITIGNORE_BLOCK) + "\n")
        return "created", None
    with open(path, encoding="utf-8-sig") as handle:
        original = handle.read()
    lines, migrated = _strip_legacy_gitignore_block(original.splitlines())
    lines, replaced = _replace_gitignore_block(lines, GITIGNORE_V2_BLOCK)
    stale = stale_osp_ignore_line(lines)
    if _has_gitignore_block(lines):
        if not (migrated or replaced):
            return "unchanged", stale
    else:
        if lines and lines[-1].strip():
            lines.append("")
        lines.extend(GITIGNORE_BLOCK)
    with open(path, "w", encoding="utf-8", newline="") as handle:
        handle.write("\n".join(lines) + "\n")
    return "updated", stale



def seed_role_worklogs(osp, bundle, write_text):
    """Create an empty worklog for every bundled role package; never rewrite.

    Returns (seeded, preserved) role ids. A role worklog that already exists
    is left byte-identical, and a package without SOUL.md is not a role.
    """
    seeded, preserved = [], []
    for role_dir in sorted(Path(bundle).glob("roles/*")):
        if not (role_dir / "SOUL.md").is_file():
            continue
        role = role_dir.name
        path = Path(osp) / "roles" / role / "worklog.jsonl"
        if path.exists():
            preserved.append(role)
            continue
        write_text("roles/%s/worklog.jsonl" % role, "")
        seeded.append(role)
    return seeded, preserved


def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        prog="osp_init", description="Initialize or refresh the .osp/ state directory")
    parser.add_argument("--root", default=None,
                        help="project root (default: TRAE_PROJECT_DIR, CLAUDE_PROJECT_DIR, or cwd)")
    return parser.parse_args(argv)


def _check_module():
    try:
        from scripts import osp_check
    except ImportError:
        try:
            import osp_check
        except ImportError:
            return None
    return osp_check


def _read_install_manifest(root):
    path = os.path.join(root, ".osp", "install.json")
    if not os.path.exists(path):
        return None, None
    try:
        with open(path, encoding="utf-8-sig") as handle:
            return path, json.load(handle)
    except Exception as exc:
        return path, {"_error": str(exc)}


def resolve_osp_root(root):
    """Resolve the bundle root: install.json -> project scripts -> this bundle."""
    note = None
    _path, data = _read_install_manifest(root)
    if isinstance(data, dict):
        recorded = data.get("osp_root")
        if recorded and os.path.isdir(recorded):
            return recorded, "install.json", None
        if recorded:
            note = f"install.json osp_root does not exist: {recorded}"
        elif "_error" in data:
            note = f"install.json unreadable: {data['_error']}"
        else:
            note = "install.json has no osp_root"
    project_script = os.path.join(root, "scripts", "osp_init.py")
    if os.path.isfile(project_script):
        return root, "project scripts", note
    own_root = str(Path(__file__).resolve().parents[1])
    if os.path.isfile(os.path.join(own_root, "scripts", "osp_init.py")):
        return own_root, "bundle", note
    return None, "none", note or "no payload root found"


def main(argv=None):
    args = parse_args([] if argv is None else argv)
    root = os.path.abspath(
        args.root
        or os.environ.get("TRAE_PROJECT_DIR")
        or os.environ.get("CLAUDE_PROJECT_DIR")
        or os.getcwd()
    )
    osp = os.path.join(root, ".osp")
    osp_check = _check_module()

    if os.path.islink(osp) or (os.path.exists(osp) and not os.path.isdir(osp)):
        print("osp-init refused: .osp is a symlink or not a directory; "
              "nothing was written.")
        return 1

    osp_preexisting = os.path.isdir(osp)
    contract_path = os.path.join(osp, "contract.json")
    state_path = os.path.join(osp, "state.md")
    contract_exists = os.path.exists(contract_path)
    state_exists = os.path.exists(state_path)
    pre = None
    if osp_check is not None:
        try:
            pre = osp_check.check(root)
        except Exception:
            pre = None
    if not osp_preexisting:
        scenario = "first init"
    elif pre is not None and pre["status"] == "healthy":
        scenario = "refresh"
    elif contract_exists and state_exists:
        scenario = "refresh"
    else:
        scenario = "partial completion"

    try:
        os.makedirs(os.path.join(osp, "context"), exist_ok=True)
    except Exception as exc:
        print(f"osp-init failed: cannot create {osp}: {exc}")
        return 1

    repo_name = os.path.basename(os.path.normpath(root))
    now = datetime.now().isoformat(timespec="seconds")

    written = []
    preserved = []
    skipped = []
    failures = []

    def write_text(rel, content):
        path = os.path.join(osp, *rel.split("/"))
        try:
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8") as handle:
                handle.write(content)
            written.append(rel)
        except Exception as exc:
            failures.append(f"{rel}: {exc}")

    # 0. OSP_ROOT resolution and manifest recording (K75)
    osp_root, osp_root_source, osp_root_note = resolve_osp_root(root)
    install_path = os.path.join(osp, "install.json")
    if osp_root and not os.path.exists(install_path):
        write_text("install.json",
                   json.dumps({"version": VERSION, "osp_root": osp_root},
                              ensure_ascii=False, indent=2))
    elif os.path.exists(install_path):
        preserved.append("install.json")

    # 0b. Project identity (read by user-scope hooks and the installer).
    config_path = os.path.join(osp, "config.json")
    config_note = "existing (preserved)"
    if os.path.exists(config_path):
        preserved.append("config.json")
    elif osp_root:
        write_text("config.json",
                   json.dumps({"version": VERSION, "osp_root": osp_root,
                               "project_id": repo_name},
                              ensure_ascii=False, indent=2))
        config_note = "created (version / osp_root / project_id)"
    else:
        skipped.append("config.json (OSP_ROOT unresolved)")
        config_note = "skipped (OSP_ROOT unresolved)"

    # 1. git digest
    is_repo, commits = git_state(root)
    git_md, digest_commits = git_summary(root) if is_repo else (None, 0)
    commit_total = max(commits, digest_commits)
    if git_md:
        write_text("context/git-summary.md", git_md)
        git_line = (f"{commit_total} commits; latest 20 distilled into "
                    ".osp/context/git-summary.md")
    elif is_repo and commit_total == 0:
        skipped.append("context/git-summary.md (git repository has no commits)")
        git_line = "0 commits; git repository has no history to distill"
    elif is_repo:
        skipped.append("context/git-summary.md (digest unavailable)")
        git_line = f"{commit_total} commits; history digest unavailable"
    else:
        skipped.append("context/git-summary.md (no git repository)")
        git_line = "no git repository; history skipped"

    # 2. structure scan + mermaid
    try:
        entries, root_files = scan_structure(root)
    except Exception as exc:
        entries, root_files = [], []
        failures.append(f"structure scan: {exc}")
    empty_project = not entries and not root_files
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
        f"- Root files ({len(root_files)}): " + (
            ", ".join(root_files[:20]) + ("…" if len(root_files) > 20 else "")
            if root_files else "(none)"),
    ]
    for name, files in entries[:MAX_DIRS]:
        arch_lines.append((f"- `{name}/` ({len(files)} entries): "
                           + ", ".join(files[:12])
                           + ("…" if len(files) > 12 else "")).rstrip())
    write_text("context/architecture.md", "\n".join(arch_lines) + "\n")

    # 3. Receipt (freshness / scope / omissions / next)
    scanned = sum(len(files) for _, files in entries) + len(root_files)
    recommended = ("Run /osp-status (help mode) to choose a workflow (MVP for an empty repository)"
                   if empty_project else
                   "Use the external TopoCodology CLI for an import-level graph (optional)")
    receipt = {
        "generator": "osp-init L0",
        "timestamp": now,
        "repo": repo_name,
        "scenario": scenario,
        "files_scanned": scanned,
        "dirs": len(entries),
        "empty_project": empty_project,
        "git_repository": is_repo,
        "git_commits_total": commit_total,
        "dependency_analysis": "not_performed",
        "dependency_analysis_reason": "L0 structural analysis has no import/dependency graph",
        "skipped_dirs": sorted(SKIP_DIRS),
        "recommended_next_action": recommended,
    }
    write_text("context/receipt.json",
               json.dumps(receipt, ensure_ascii=False, indent=2))

    # 4. Contract + state + ledger (existing files are never overwritten)
    mode_note = None
    if not contract_exists:
        write_text("contract.json",
                   json.dumps(DEFAULT_CONTRACT, ensure_ascii=False, indent=2))
        effective_mode = DEFAULT_CONTRACT["mode"]
    else:
        preserved.append("contract.json")
        try:
            with open(contract_path, encoding="utf-8-sig") as handle:
                effective_mode = json.load(handle).get(
                    "mode", DEFAULT_CONTRACT["mode"])
        except Exception:
            effective_mode = DEFAULT_CONTRACT["mode"]
            mode_note = "contract unreadable; left untouched; mode unverified"

    if not state_exists:
        write_text("state.md", STATE_TEXT)
    else:
        preserved.append("state.md")

    ledger_path = os.path.join(osp, "ledger.jsonl")
    if not os.path.exists(ledger_path):
        write_text("ledger.jsonl", "")
    else:
        preserved.append("ledger.jsonl")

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
            written.append("kanban.md")
            board_note = "created (canonical empty board)"
        else:
            preserved.append("kanban.md")
    except Exception as exc:
        board_note = "skipped (warning above)"
        failures.append(f"kanban.md: {exc}")
        print(f"- board warning: {exc}")

    # 6. Capability inventory (per-agent skills / plugins / MCP / CLIs)
    capability_data = None
    capability_path = None
    try:
        try:
            from scripts import osp_capabilities
        except ImportError:
            import osp_capabilities
        capability_data = osp_capabilities.scan(root, Path.home())
        capability_path = osp_capabilities.write(
            root, Path.home(), result=capability_data, full=True
        )
        written.append("capabilities.md")
        written.append("capabilities-full.json")
    except Exception as exc:
        print(f"- capability scan warning: {exc}")
        skipped.append("capabilities.md (scan failed)")
        skipped.append("capabilities-full.json (scan failed)")

    # 6b. Role worklogs (empty files for every bundled role package; needed by
    #     `osp_brief` / dispatch, which refuse a role without a worklog).
    seeded_roles, kept_roles = [], []
    roles_note = "skipped (OSP_ROOT unresolved)"
    if osp_root:
        try:
            seeded_roles, kept_roles = seed_role_worklogs(
                osp, osp_root, write_text)
            roles_note = ("%d seeded, %d preserved"
                          % (len(seeded_roles), len(kept_roles)))
        except Exception as exc:
            failures.append(f"roles: {exc}")
            roles_note = "skipped (warning above)"
            print(f"- role worklog warning: {exc}")

    # 7. .gitignore provisioning (idempotent; only the managed block).
    #    Missing file -> create; missing block -> append; legacy per-file
    #    block -> replace; block present -> no write at all (bytes unchanged).
    gitignore_path = os.path.join(root, ".gitignore")
    try:
        status, stale = provision_gitignore(gitignore_path)
        if status == "unchanged":
            preserved.append(".gitignore (project root)")
        else:
            written.append(".gitignore (project root)")
        if stale:
            print(f"- gitignore warning: line {stale} `.osp/` excludes the whole "
                  "directory and defeats the worklog re-inclusions; remove that "
                  "line to sync kanban and role worklogs")
    except Exception as exc:
        failures.append(f".gitignore: {exc}")

    # stdout digest (relayed by the /osp-init command)
    print(f"OSP L0 initialization complete: {repo_name}")
    print(f"- Root: {root}")
    if osp_root:
        print(f"- OSP_ROOT: {osp_root} (source: {osp_root_source})")
    else:
        print(f"- OSP_ROOT: unresolved ({osp_root_note or 'not found'})")
    if osp_root_note:
        print(f"- OSP_ROOT warning: {osp_root_note}")
    print(f"- Scenario: {scenario}")
    print(f"- Scanned {scanned} files across {len(entries)} directories "
          f"(skipped: {', '.join(sorted(SKIP_DIRS)[:6])}…)")
    if empty_project:
        print("- Empty project: 0 directories, 0 files (no structure yet)")
    print(f"- git history: {git_line}")
    print("- Structure map (directory-level): .osp/context/architecture.md (mermaid previewable)")
    print("- Receipt: .osp/context/receipt.json (dependency analysis = not performed, L0 honest boundary)")
    print(f"- Enforcement mode: {effective_mode}")
    if mode_note:
        print(f"- Contract: {mode_note}")
    print("- Three-line status: .osp/state.md | ledger: .osp/ledger.jsonl")
    print(f"- Kanban: .osp/kanban.md — {board_note}; created only when missing, existing rows preserved")
    print(f"- Project identity: .osp/config.json — {config_note}")
    print(f"- Role worklogs: .osp/roles/<id>/worklog.jsonl — {roles_note}")
    if capability_data is not None and capability_path is not None:
        print(f"- Capability inventory: {capability_path}")
        print("- Full inventory: .osp/capabilities-full.json (query with --find; never read whole)")
        print(
            f"  agents: {len(capability_data['agents'])}; "
            f"project skills: {len(capability_data['project_skills'])}; "
            f"plugins: {len(capability_data['plugins'])}; "
            f"MCP servers: {len(capability_data['mcp_servers'])}; "
            f"CLIs: {len(capability_data['clis'])}"
        )
    else:
        print("- Capability inventory: skipped (scan failed)")
    print("- Written: " + (", ".join(written) if written else "(none)"))
    print("- Preserved: " + (", ".join(preserved) if preserved else "(none)"))
    print("- Skipped: " + (", ".join(skipped) if skipped else "(none)"))
    if failures:
        print("- Failed: " + "; ".join(failures))

    if osp_check is not None:
        try:
            post = osp_check.check(root)
            issues = len(post["missing"]) + len(post["corrupt"])
            print(f"- Check: {post['status']} "
                  + (f"({issues} issue(s))" if issues else "(ok)"))
        except Exception as exc:
            print(f"- Check: skipped ({exc})")
    else:
        print("- Check: skipped (checker unavailable)")

    if failures and not written:
        print("- Next: fix permissions on .osp and rerun; nothing was written.")
        return 1
    if failures:
        print("- Next: fix the failed writes above and rerun when convenient.")
    return 0


if __name__ == "__main__":
    try:
        sys.stdout = io.TextIOWrapper(
            sys.stdout.buffer, encoding="utf-8", errors="replace"
        )
    except Exception:
        pass
    sys.exit(main(sys.argv[1:]))
