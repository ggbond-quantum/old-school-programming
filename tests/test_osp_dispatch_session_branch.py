"""The AM dispatch norm: work dir first, one child branch per bot session.

K89 pinned the project worktree base path. K90 closes the remaining gaps:
the AM must capture the client's working directory before triage, create the
session branch explicitly with `orca worktree create`, and never nest a worker
under its own workspace with `new-child` / `new-top-level`.
"""
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]


def read(path: str) -> str:
    return " ".join((REPO / path).read_text(encoding="utf-8").split())


def test_am_role_requires_the_working_directory_before_triage():
    am = read("roles/am/SKILL.md")
    assert "Work dir:" in am
    assert "Worktree root:" in am
    assert "working directory" in am
    assert "ask the client" in am
    assert "orca worktree create" in am
    assert "one child branch" in am


def test_triage_refuses_without_a_working_directory():
    triage = read("skills/osp-triage/SKILL.md")
    assert "Work dir:" in triage
    assert "Worktree root:" in triage
    assert "ask the client" in triage
    assert "do not create" in triage


def test_dispatch_creates_the_session_branch_explicitly():
    dispatch = read("skills/osp-dispatch/SKILL.md")
    assert "orca worktree create" in dispatch
    assert "worker-start --worktree path:<path>" in dispatch
    assert "Worktree root:" in dispatch
    assert "--worktree new-child" not in dispatch
    assert "--worktree new-top-level" not in dispatch
    assert "one child branch" in dispatch
    assert "never reuse" in dispatch


def test_protocol_binds_one_child_branch_to_one_session():
    protocol = read("skills/osp-workflow/protocol.md")
    assert "one child branch" in protocol
    assert "never reused" in protocol
    assert "bot session" in protocol
