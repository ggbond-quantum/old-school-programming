"""CLI smoke for roleloader rename-role: files, ledger, DB, and commit gate."""

import json
import os
import shutil
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request
from contextlib import contextmanager
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
ROLELOADER = REPO_ROOT / "scripts" / "roleloader.mjs"
NODE = shutil.which("node")

pytestmark = pytest.mark.skipif(NODE is None, reason="node is not on PATH")

ROLE_TOML = """[role]
id = "{role_id}"
name = "{name}"
title = "Architect"
icon = "🏗️"
role = "System architect"
identity = "Keeps invariants explicit."
communication_style = "Direct."

[activation]
prepend = []
append = []
persistent_facts = []

[[menu]]
code = "CA"
description = "Check architecture"
prompt = "Review the architecture invariants."
"""

SKILL_MD = """# Role

This package lives in `roles/{role_id}/`.

Load: `node scripts/roleloader.mjs load {role_id} --json`.
"""

# server/worklogs.py writes date, summary, files, commit_hash, run_id — no
# role_id key. The migration moves this file unchanged, so the original bytes
# must survive the rename.
ORIGINAL_LEDGER = (
    '{"date": "2026-11-03", "summary": "Before the id migration", '
    '"files": [], "commit_hash": null, "run_id": null}\n'
)

MIGRATION_FILES = [
    "roles/win/role.toml",
    "roles/win/SKILL.md",
    ".osp/roles/win/worklog.jsonl",
    "roles/architect/role.toml",
    "roles/architect/SKILL.md",
    ".osp/roles/architect/worklog.jsonl",
]

LAUNCHER = """import sys
from pathlib import Path

sys.path.insert(0, sys.argv[3])

import uvicorn
from server.app import create_app

root = Path(sys.argv[1]).resolve()
port = int(sys.argv[2])
app = create_app(
    root=root,
    roles_dir=root / "roles",
    db_path=root / ".osp" / "roles.db",
)
server = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=port, log_level="error"))
app.state.uvicorn_server = server
server.run()
"""


def write_package(roles: Path, role_id: str, name: str = "Winston") -> None:
    package = roles / role_id
    package.mkdir(parents=True)
    (package / "role.toml").write_text(
        ROLE_TOML.format(role_id=role_id, name=name), encoding="utf-8"
    )
    (package / "SKILL.md").write_text(
        SKILL_MD.format(role_id=role_id), encoding="utf-8"
    )


def git(root: Path, *args: str) -> str:
    result = subprocess.run(
        ["git", *args], cwd=str(root), capture_output=True, text=True, check=True
    )
    return result.stdout


def init_empty_repo(root: Path) -> None:
    root.mkdir(parents=True)
    git(root, "init")
    git(root, "config", "user.email", "test@example.com")
    git(root, "config", "user.name", "Test")
    (root / "a.txt").write_text("a\n", encoding="utf-8")
    git(root, "add", "a.txt")
    git(root, "commit", "-m", "init")


def init_migration_repo(root: Path) -> None:
    root.mkdir(parents=True)
    git(root, "init")
    git(root, "config", "user.email", "test@example.com")
    git(root, "config", "user.name", "Test")
    write_package(root / "roles", "architect")
    ledger = root / ".osp" / "roles" / "architect" / "worklog.jsonl"
    ledger.parent.mkdir(parents=True)
    ledger.write_text(ORIGINAL_LEDGER, encoding="utf-8")
    (root / "a.txt").write_text("a\n", encoding="utf-8")
    git(root, "add", "-A")
    git(root, "commit", "-m", "init")


def clean_env(port: int) -> dict:
    env = os.environ.copy()
    for key in ("OSP_RUNTIME_DIR", "OSP_PROJECT", "OSP_ROLES_DIR", "OSP_ROLE_PORT"):
        env.pop(key, None)
    env["OSP_ROLE_PORT"] = str(port)
    return env


def free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def http_json(port: int, path: str, method: str = "GET", body=None) -> dict:
    data = None if body is None else json.dumps(body).encode("utf-8")
    request = urllib.request.Request(
        f"http://127.0.0.1:{port}{path}", data=data, method=method
    )
    if data is not None:
        request.add_header("Content-Type", "application/json")
    with urllib.request.urlopen(request, timeout=5) as response:
        return json.loads(response.read().decode("utf-8"))


def http_status(port: int, path: str) -> int:
    try:
        with urllib.request.urlopen(
            f"http://127.0.0.1:{port}{path}", timeout=5
        ) as response:
            return response.status
    except urllib.error.HTTPError as exc:
        return exc.code


@contextmanager
def running_server(root: Path):
    port = free_port()
    launcher = root / "serve_temp.py"
    launcher.write_text(LAUNCHER, encoding="utf-8")
    log_path = root / "server.log"
    log = log_path.open("w", encoding="utf-8")
    process = subprocess.Popen(
        [sys.executable, str(launcher), str(root), str(port), str(REPO_ROOT)],
        cwd=str(root),
        env=clean_env(port),
        stdout=log,
        stderr=subprocess.STDOUT,
    )
    try:
        deadline = time.monotonic() + 30
        while time.monotonic() < deadline:
            try:
                if http_json(port, "/api/health").get("status") == "ok":
                    break
            except Exception:
                pass
            time.sleep(0.2)
        else:
            raise AssertionError(
                f"server did not start: {log_path.read_text(encoding='utf-8')}"
            )
        yield port
    finally:
        try:
            http_json(port, "/api/shutdown", method="POST")
        except Exception:
            pass
        try:
            process.wait(timeout=10)
        except subprocess.TimeoutExpired:
            process.terminate()
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()
        log.close()
        for _ in range(20):
            shutil.rmtree(root, ignore_errors=True)
            if not root.exists():
                break
            time.sleep(0.1)


def run_rename(root: Path, port: int, *extra: str) -> subprocess.CompletedProcess:
    command = [
        NODE,
        str(ROLELOADER),
        "rename-role",
        "architect",
        "win",
        "--project",
        str(root),
        *extra,
    ]
    return subprocess.run(
        command,
        cwd=str(REPO_ROOT),
        env=clean_env(port),
        capture_output=True,
        text=True,
        timeout=120,
    )


def test_rename_role_moves_files_and_commits_deletion(tmp_path):
    root = tmp_path / "project"
    init_migration_repo(root)
    ledger_old = root / ".osp" / "roles" / "architect" / "worklog.jsonl"

    with running_server(root) as port:
        seeded = http_json(
            port,
            "/api/worklogs",
            method="POST",
            body={"role_id": "architect", "summary": "Before the id migration"},
        )
        assert seeded["role_id"] == "architect"
        ledger_old.write_text(ORIGINAL_LEDGER, encoding="utf-8")
        assert (
            git(
                root,
                "status",
                "--porcelain",
                "--",
                "roles/architect",
                ".osp/roles/architect/worklog.jsonl",
            ).strip()
            == ""
        )

        result = run_rename(root, port, "--yes")
        assert result.returncode == 0, result.stderr

        assert not (root / "roles" / "architect").exists()
        assert (root / "roles" / "win" / "role.toml").is_file()
        toml = (root / "roles" / "win" / "role.toml").read_text(encoding="utf-8")
        assert 'id = "win"' in toml
        assert 'id = "architect"' not in toml
        skill = (root / "roles" / "win" / "SKILL.md").read_text(encoding="utf-8")
        assert "roles/win/" in skill and "roles/architect/" not in skill
        assert "load win" in skill and "load architect" not in skill

        ledger_new = root / ".osp" / "roles" / "win" / "worklog.jsonl"
        assert ledger_new.is_file()
        assert ledger_new.read_text(encoding="utf-8") == ORIGINAL_LEDGER
        assert not (root / ".osp" / "roles" / "architect").exists()
        assert not (root / ".osp" / "roles.migration.lock").exists()

        backups = list((root / ".osp" / "migrations").glob("*-architect"))
        assert len(backups) == 1
        assert (backups[0] / "roles" / "role.toml").is_file()
        assert (
            backups[0] / "ledger" / "worklog.jsonl"
        ).read_text(encoding="utf-8") == ORIGINAL_LEDGER

        assert http_status(port, "/api/roles/win") == 200
        assert http_status(port, "/api/roles/architect") == 404
        logs = http_json(port, "/api/worklogs?role_id=win")
        assert [item["summary"] for item in logs] == ["Before the id migration"]
        assert http_json(port, "/api/worklogs?role_id=architect") == []

        # The hint must list both new and old files so the gate deletes the old paths.
        assert "roles/architect/role.toml" in result.stdout

        request = http_json(
            port,
            "/api/commits/requests",
            method="POST",
            body={
                "role_id": "win",
                "task": "Verify id migration",
                "message": "Migrate architect to win",
                "files": MIGRATION_FILES,
            },
        )
        assert request["status"] == "pending"
        approved = http_json(
            port,
            f"/api/commits/requests/{request['id']}/approve",
            method="POST",
            body={"note": ""},
        )
        assert approved["status"] == "committed"

        tree = git(root, "ls-tree", "-r", "HEAD", "--name-only").splitlines()
        assert not any(name.startswith("roles/architect/") for name in tree)
        assert not any(name.startswith(".osp/roles/architect/") for name in tree)
        assert "roles/win/role.toml" in tree
        assert "roles/win/SKILL.md" in tree
        assert ".osp/roles/win/worklog.jsonl" in tree
        assert git(root, "status", "--porcelain", "--", "roles/architect").strip() == ""
        assert (
            git(root, "status", "--porcelain", "--", ".osp/roles/architect").strip()
            == ""
        )


def test_git_mv_falls_back_to_rename_for_untracked_package(tmp_path):
    root = tmp_path / "project"
    init_empty_repo(root)
    write_package(root / "roles", "architect")

    with running_server(root) as port:
        result = run_rename(root, port, "--yes")
        assert result.returncode == 0, result.stderr

        assert not (root / "roles" / "architect").exists()
        assert (root / "roles" / "win" / "role.toml").is_file()
        assert 'id = "win"' in (
            root / "roles" / "win" / "role.toml"
        ).read_text(encoding="utf-8")
        assert http_status(port, "/api/roles/win") == 200
        assert http_status(port, "/api/roles/architect") == 404
