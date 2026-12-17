"""K108: one path — AM router, PM worker lead, Orca adapter; no relay/direct modes."""

from __future__ import annotations

from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SKILLS = REPO / "skills"
ROLES = REPO / "roles"
ADAPTER = SKILLS / "osp-workflow" / "protocol.md"
DISPATCH = SKILLS / "osp-dispatch" / "SKILL.md"


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def test_adapter_contract_covers_the_whole_handoff():
    text = read(ADAPTER)
    for token in ("Orca adapter", "Events and triggers"):
        assert token in text, token


def test_no_mode_field_outside_the_prohibition():
    allowed = {"protocol.md"}
    for path in list(SKILLS.rglob("*.md")) + list(ROLES.rglob("*.md")):
        if "client_interaction" in read(path):
            assert path.name in allowed, path


def test_am_and_dispatch_use_the_orca_handoff():
    text = read(ADAPTER)
    assert "### Handoffs" in text


def test_one_session_window_handles_one_item():
    """Every handoff opens a fresh window (`--chat new`)."""
    assert "--chat new" in read(DISPATCH)
