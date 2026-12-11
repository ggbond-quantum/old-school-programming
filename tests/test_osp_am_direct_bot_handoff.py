"""Direct mode must hand off to the owning bot and stop on handoff failure.

Observed on 2026-12-09: the AM started a worker instead of handing the next
stage to the owning role's bot, and after a failed bot wake it continued with a
worker. The expected contract is a bot handoff via
`orca orchestration send --to bot:<name> --type handoff`, with a hard stop on
failure and no worker or L0 fallback.
"""
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]


def read(path: str) -> str:
    return " ".join((REPO / path).read_text(encoding="utf-8").split())


def test_am_role_hands_off_to_the_owning_bot():
    am = read("roles/am/SKILL.md")
    assert "direct-mode handoff" in am
    assert "--to bot:<name>" in am
    assert "--type handoff" in am
    assert "orca bot list" in am
    assert "ROUTING_GAP" in am


def test_am_role_stops_when_the_handoff_fails():
    am = read("roles/am/SKILL.md")
    assert "never start a worker" in am
    assert "blocked" in am
    assert "never fall back to L0" in am


def test_dispatch_refuses_worker_substitution():
    dispatch = read("skills/osp-triage/references/osp-dispatch.md")
    assert "direct-mode handoff" in dispatch
    assert "--to bot:<name> --type handoff" in dispatch
    assert "not a direct-mode fallback" in dispatch


def test_protocol_stage_handoff_delivers_to_the_bot():
    protocol = read("skills/osp-workflow/protocol.md")
    assert "direct-mode handoff" in protocol
    assert "--type handoff" in protocol
    assert "never start a worker" in protocol


def test_workflow_core_names_the_stop_rule():
    workflow = read("skills/osp-workflow/protocol.md")
    assert "direct-mode handoff" in workflow
    assert "never start a worker" in workflow


def test_am_pre_creates_the_item_workspace_before_handoff():
    am = read("roles/am/SKILL.md")
    assert "pre-creates the item workspace" in am
    assert "orca worktree create" in am
    assert "placement self-check" in am
    assert "ask the user" in am


def test_protocol_self_check_is_the_fallback():
    protocol = read("skills/osp-workflow/protocol.md")
    assert "Placement self-check" in protocol
    assert "pre-creates the item workspace" in protocol
    assert "ask the user" in protocol
