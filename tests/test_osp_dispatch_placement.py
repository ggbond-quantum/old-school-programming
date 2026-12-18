"""Dispatch placement follows Orca's receipts, not an OSP-side root.

Observed failure (K89 era): a bot-created worktree lived at
C:/Users/fred/orca/workspaces/jianzi/K5-component-editing while the repository
was E:/Projects/jianzi. K94 resolves this the Orca-native way: placement
follows Orca's own project settings and the `orca worktree create` receipt is
the truth; the OSP-side path contract (root record, base-path pinning, the
C: default refusal, root-escape failure) is cut. `Project dir:` stays recorded
as the repo ground truth.
"""
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]


def read(path: str) -> str:
    return " ".join((REPO / path).read_text(encoding="utf-8").split())


def test_dispatch_follows_the_receipt_path():
    dispatch = read("skills/osp-dispatch/SKILL.md")
    assert "receipt" in dispatch
    assert "orca worktree create" in dispatch
    assert "Project dir:" in dispatch


def test_handoff_carries_placement_in_the_brief():
    """K143: Orca opens bot chats in the bot's default workspace, so the
    brief carries the placement and the receiver is cd-first."""
    dispatch = read("skills/osp-dispatch/SKILL.md")
    execution = read("skills/osp-dispatch/references/execution.md")
    protocol = read("skills/osp-workflow/protocol.md")
    assert "## Working directory" in dispatch
    assert "--placement <receipt-path>" in dispatch
    assert "placement-less" in dispatch.lower()
    assert "## Working directory" in execution
    assert "--placement <receipt-path>" in execution
    assert "placement-less dispatch" in execution
    assert "## Working directory" in protocol
