#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Standalone OSP hook dispatcher (SessionStart/PreToolUse/PostToolUse/Stop).

Design principles (from the feasibility study's mechanism list):
- Honest degradation: any internal error exits silently (exit 0, no output);
  the agent's main flow is never broken.
- OBSERVING -> ARMED progressive adoption: record only by default, block later.
- Blocks use semantic reason codes + resolution paths, not prose walls.
- State lives in .osp/ (files are truth); SessionStart injects only a
  three-line digest (context-cost discipline).

Standard library only; no server or CLI import.
"""

import json
import os
import re
import sys
import traceback
from datetime import datetime

DEP_FILES = re.compile(
    r"(^|[\\/])(package(-lock)?\.json|yarn\.lock|pnpm-lock\.ya?ml|requirements(-.*)?\.txt|"
    r"pyproject\.toml|Pipfile|setup\.py|Cargo\.toml|go\.mod|go\.sum|Gemfile|pom\.xml|"
    r"build\.gradle|composer\.json)$",
    re.IGNORECASE,
)
HASH_INTENT = re.compile(r"sha-?256|sha-?1|md5|hashlib|checksum", re.IGNORECASE)
PATH_LIKE = re.compile(r"^[A-Za-z]:[\\/].+|[\\/].+|^\.{0,2}[\\/][\w.\-\\/]+$")

OSP_OUT = "OSP_OUT_OF_SCOPE"
OSP_HASH = "OSP_UNREQUESTED_HASH"
OSP_DEPS = "OSP_DEPS_NEED_APPROVAL"
OSP_GATE = "OSP_EVIDENCE_GATE"
OSP_HAND_EDIT = "OSP_STATE_HAND_EDIT"


def project_dir(payload):
    env = os.environ.get("TRAE_PROJECT_DIR") or os.environ.get("CLAUDE_PROJECT_DIR")
    if env and os.path.isdir(env):
        return env
    return payload.get("cwd") or os.getcwd()


def bundle_root():
    """The installed bundle root: the parent of this hook's ``scripts/`` dir."""
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def osp_path(root, *parts):
    return os.path.join(root, ".osp", *parts)


def read_contract(root):
    try:
        with open(osp_path(root, "contract.json"), encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return None


def norm(root, path):
    if not os.path.isabs(path):
        path = os.path.join(root, path)
    return os.path.normcase(os.path.abspath(path))


def ledger_append(root, record):
    try:
        os.makedirs(osp_path(root), exist_ok=True)
        rec = dict(record)
        rec["ts"] = datetime.now().isoformat(timespec="seconds")
        with open(osp_path(root, "ledger.jsonl"), "a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    except Exception:
        pass


PATHISH_KEYS = {"file_path", "filepath", "path", "file", "file_name", "filename",
                "target_file", "notebook_path", "absolute_path", "relative_path"}


def collect_paths(tool_input):
    """Extract file paths from tool input: path-like keys are trusted directly;
    untyped strings must look like paths."""
    found = []

    def walk(key, v):
        if isinstance(v, str):
            kl = key.strip().lower() if key else ""
            if v and (kl in PATHISH_KEYS or kl.endswith("_path") or kl.endswith("_file")):
                found.append(v)
            elif PATH_LIKE.match(v):
                found.append(v)
        elif isinstance(v, dict):
            for k2, v2 in v.items():
                walk(k2, v2)
        elif isinstance(v, list):
            for x in v:
                walk(key, x)

    walk(None, tool_input or {})
    return found


def is_single_writer_state(root, path):
    """True for machine-owned state: the kanban and role worklog files.

    Scripts (osp_board.py / osp_events.py) are the only writers; agent
    Write/Edit-family tools must go through them.
    """
    fn = norm(root, path)
    if fn == norm(root, osp_path(root, "kanban.md")):
        return True
    roles = norm(root, osp_path(root, "roles")) + os.sep
    suffix = os.sep + "worklog.jsonl"
    if fn.startswith(roles) and fn.endswith(suffix):
        role = fn[len(roles):-len(suffix)]
        return bool(role) and os.sep not in role
    return False


def serialize(obj):
    try:
        return json.dumps(obj, ensure_ascii=False)
    except Exception:
        return str(obj)


def update_state(root, event, tool, files):
    """Maintain the .osp/state.md three-line status + step count."""
    try:
        sp = osp_path(root, "state.md")
        os.makedirs(osp_path(root), exist_ok=True)
        desc = ", ".join(os.path.basename(x) for x in files[:3]) or "-"
        current, last, nxt, steps = "(not set)", "-", "(pending)", 0
        enforcement, health = "OBSERVING", "(pending)"
        if os.path.exists(sp):
            with open(sp, encoding="utf-8") as f:
                for line in f:
                    if line.startswith("| Current task"):
                        current = line.split("|")[2].strip()
                    elif line.startswith("| Last action"):
                        last = line.split("|")[2].strip()
                    elif line.startswith("| Next step"):
                        nxt = line.split("|")[2].strip()
                    elif line.startswith("| Steps"):
                        try:
                            steps = int(line.split("|")[2].strip() or 0)
                        except ValueError:
                            steps = 0
                    elif line.startswith("| Enforcement"):
                        enforcement = line.split("|")[2].strip()
                    elif line.startswith("| Health"):
                        health = line.split("|")[2].strip()
        contract = read_contract(root)
        if contract:
            enforcement = contract.get("mode", enforcement)
        if event == "PostToolUse":
            last = f"{tool} -> {desc}"
            steps += 1
            nxt = "(pending)"
        with open(sp, "w", encoding="utf-8") as f:
            f.write("# OSP state (machine-maintained; do not edit by hand; view via /osp-status)\n\n")
            f.write(f"| Current task | {current} |\n")
            f.write(f"| Last action | {last} |\n")
            f.write(f"| Next step | {nxt} |\n")
            f.write(f"| Steps | {steps} |\n")
            f.write(f"| Enforcement | {enforcement} |\n")
            f.write(f"| Health | {health} |\n")
    except Exception:
        pass


# ---------------- Event handlers ----------------

def on_session_start(root, payload):
    sp = osp_path(root, "state.md")
    contract = read_contract(root)
    root_hint = f"OSP_ROOT={bundle_root()} (scripts/templates relative to it)"
    if contract and os.path.exists(sp):
        mode = contract.get("mode", "OBSERVING")
        with open(sp, encoding="utf-8") as f:
            lines = [l.strip("| \n") for l in f if l.startswith("|")][:4]
        ctx = ("[OSP] " + " / ".join(lines)
               + f" | mode {mode} | {root_hint}"
               + " | explain /osp-why | status /osp-status")
        try:
            try:
                from scripts import osp_trigger
            except ImportError:
                import osp_trigger
            pending = osp_trigger.pending_count(root)
            if pending:
                ctx += f" | triggers {pending}"
        except Exception:
            pass
    else:
        ctx = ("[OSP] Project not initialized: run /osp-init to build the state "
               f"directory and architecture digest. | {root_hint}")
    return {"hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": ctx}}


def on_pre_tool_use(root, payload):
    contract = read_contract(root)
    if not contract:
        return {}
    mode = contract.get("mode", "OBSERVING")
    tool = payload.get("tool_name") or payload.get("llm_tool_name") or "?"
    tool_input = payload.get("tool_input") or {}
    files = collect_paths(tool_input)
    blob = serialize(tool_input)

    decision, reason = None, None

    # Single-writer state (deny tier): kanban/worklog are script-owned.
    # Cover every edit-tool family routed by osp_install.HOOK_MATCHER
    # (Write|Edit|Replace|Apply|Save), e.g. codex apply_patch, gemini replace.
    tool_lower = str(tool).lower()
    edit_tool = any(k in tool_lower
                    for k in ("write", "edit", "replace", "apply", "save"))
    if edit_tool and files:
        if any(is_single_writer_state(root, f) for f in files):
            decision, reason = "deny", OSP_HAND_EDIT

    # Boundary check (deny tier)
    scope = contract.get("files_scope")
    if decision is None and scope and files:
        for f in files:
            fn = norm(root, f)
            if not any(
                fn == norm(root, s) or fn.startswith(norm(root, s) + os.sep)
                for s in scope
            ):
                decision, reason = "deny", OSP_OUT
                break

    # Dependency-manifest edits (ask tier)
    if decision is None and contract.get("deps", "ask") == "ask":
        if any(DEP_FILES.search(f) for f in files):
            decision, reason = "ask", OSP_DEPS

    # Unrequested hash operations (ask tier)
    if decision is None and contract.get("hash", "ask") == "ask":
        if HASH_INTENT.search(blob):
            decision, reason = "ask", OSP_HASH

    ledger_append(root, {
        "event": "PreToolUse", "tool": tool, "file": files[0] if files else "",
        "would_block": decision is not None, "reason": reason or "", "mode": mode,
    })

    if decision and mode == "ARMED":
        if reason == OSP_HAND_EDIT:
            detail = ("machine-owned state; write via scripts/osp_events.py "
                      "or scripts/osp_board.py")
        else:
            detail = "boundary block (resolution via /osp-why)"
        return {"hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": decision,
            "permissionDecisionReason": f"{reason}: {detail}",
        }}
    return {}


def on_post_tool_use(root, payload):
    contract = read_contract(root)
    if not contract:
        return {}
    tool = payload.get("tool_name") or payload.get("llm_tool_name") or "?"
    files = collect_paths(payload.get("tool_input") or {})
    update_state(root, "PostToolUse", tool, files)
    ledger_append(root, {
        "event": "PostToolUse", "tool": tool, "file": files[0] if files else "",
        "would_block": False, "reason": "", "mode": contract.get("mode", "OBSERVING"),
    })
    return {}


def on_stop(root, payload):
    contract = read_contract(root)
    if not contract:
        return {}
    mode = contract.get("mode", "OBSERVING")
    plan_path = osp_path(root, "plan.md")
    unchecked = []
    if os.path.exists(plan_path):
        with open(plan_path, encoding="utf-8") as f:
            for line in f:
                if line.strip().startswith("- [ ]"):
                    item = line.strip()[5:].strip()
                    if item and item.lower() != "…":
                        unchecked.append(item)
    ledger_append(root, {
        "event": "Stop", "tool": "", "file": "",
        "would_block": bool(unchecked) and mode == "ARMED",
        "reason": OSP_GATE if unchecked else "", "mode": mode,
    })
    if unchecked and mode == "ARMED":
        listing = "\n".join(f"- {x}" for x in unchecked[:5])
        return {"decision": "block",
                "reason": f"{OSP_GATE}: completion criteria not all satisfied; continue or check them off:\n{listing}\n(if criteria are stale, update .osp/plan.md before wrapping up)"}
    return {}


HANDLERS = {
    "SessionStart": on_session_start,
    "PreToolUse": on_pre_tool_use,
    "PostToolUse": on_post_tool_use,
    "Stop": on_stop,
    "UserPromptSubmit": lambda r, p: {},
    "Notification": lambda r, p: {},
}


def log_error(root, payload, error):
    """Record a hook failure in .osp/hook-errors.log; never raises."""
    try:
        os.makedirs(osp_path(root), exist_ok=True)
        record = {
            "ts": datetime.now().isoformat(timespec="seconds"),
            "event": payload.get("hook_event_name", ""),
            "error": f"{type(error).__name__}: {error}",
            "traceback": traceback.format_exc(),
        }
        with open(osp_path(root, "hook-errors.log"), "a", encoding="utf-8") as f:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")
    except Exception:
        pass


def handle(payload) -> dict:
    """Dispatch one already-parsed payload; unknown events return ``{}``."""
    event = payload.get("hook_event_name", "")
    handler = HANDLERS.get(event)
    if not handler:
        return {}
    return handler(project_dir(payload), payload) or {}


def _read_stdin() -> str:
    """Read stdin as UTF-8 on every platform, degrading to text mode."""
    try:
        raw = sys.stdin.buffer.read()
    except AttributeError:
        return sys.stdin.read() or ""
    if isinstance(raw, bytes):
        return raw.decode("utf-8", "replace")
    return raw or ""


def _emit(obj) -> None:
    """Print one JSON object as UTF-8 without depending on console encoding."""
    line = json.dumps(obj, ensure_ascii=False)
    try:
        sys.stdout.buffer.write(line.encode("utf-8") + b"\n")
        sys.stdout.buffer.flush()
    except AttributeError:
        print(line)


def main() -> int:
    """Run one hook event from stdin; always returns 0 (honest degradation)."""
    payload = {}
    try:
        payload = json.loads(_read_stdin() or "{}")
        if isinstance(payload, dict) and "--user-scope" in sys.argv:
            root = project_dir(payload)
            if not os.path.isfile(osp_path(root, "config.json")):
                # A user-level hook must be inert outside OSP projects.
                return 0
        out = handle(payload if isinstance(payload, dict) else {})
        if out:
            _emit(out)
        return 0
    except Exception as error:
        # Honest degradation: record the failure, keep the agent flow unbroken
        try:
            root = project_dir(payload if isinstance(payload, dict) else {})
        except Exception:
            root = os.getcwd()
        log_error(root, payload if isinstance(payload, dict) else {}, error)
        return 0


if __name__ == "__main__":
    sys.exit(main())
