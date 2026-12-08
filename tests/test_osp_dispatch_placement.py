"""Orca dispatch must keep worker worktrees on the repository drive.

Observed failure: a bot-created worktree lived at
C:/Users/fred/orca/workspaces/jianzi/K5-component-editing while the repository
was E:/Projects/jianzi, because the project setup had no worktreeBasePath and
`worker-start --worktree new-child` used the C: default root.
"""
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]


def read(path: str) -> str:
    return " ".join((REPO / path).read_text(encoding="utf-8").split())


def test_dispatch_pins_the_worktree_base_path_to_the_repository_drive():
    dispatch = read("skills/osp-dispatch/SKILL.md")
    assert "orca project setups --json" in dispatch
    assert "--worktree-base-path" in dispatch
    assert "%USERPROFILE%\\orca\\workspaces" in dispatch
    assert "worktree path in the receipt" in dispatch
    assert "placement failure" in dispatch


def test_workflow_core_carries_the_placement_rule():
    workflow = read("skills/osp-workflow/SKILL.md")
    assert "worktree-base-path" in workflow
    assert "%USERPROFILE%\\orca\\workspaces" in workflow


def test_am_dispatch_step_refuses_the_system_drive_default():
    am = read("roles/am/SKILL.md")
    assert "worktree-base-path" in am
    assert "%USERPROFILE%\\orca\\workspaces" in am
