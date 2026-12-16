"""K108: one path — AM router, PM worker lead, Orca adapter; no relay/direct modes."""

from __future__ import annotations

import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SKILLS = REPO / "skills"
ROLES = REPO / "roles"
ADAPTER = SKILLS / "osp-workflow" / "orca-adapter.md"


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def test_adapter_contract_covers_the_whole_handoff():
    text = read(ADAPTER)
    for token in (
        "Orca adapter",
        "one Orca workspace",
        "AM -> PM",
        "PM -> specialist",
        "Events and triggers",
        "Presentation",
        "No `client_interaction`",
    ):
        assert token in text, token


def test_no_mode_field_outside_the_prohibition():
    allowed = {"orca-adapter.md", "protocol.md"}
    for path in list(SKILLS.rglob("*.md")) + list(ROLES.rglob("*.md")):
        if "client_interaction" in read(path):
            assert path.name in allowed, path


def test_no_relay_mode_outside_the_prohibition():
    for path in list(SKILLS.rglob("*.md")) + list(ROLES.rglob("*.md")):
        if path == ADAPTER:
            continue
        assert not re.search(r"\brelay\b", read(path), re.I), path


def test_pm_has_one_flow_and_no_relay_router_section():
    text = read(ROLES / "pm" / "SKILL.md")
    assert "## Delivery duties" in text
    assert "## Relay router duties" not in text
    assert "## Direct-mode duties" not in text
    assert "client_interaction" not in text


def test_am_and_dispatch_use_the_orca_handoff():
    am = read(ROLES / "am" / "SKILL.md")
    dispatch = read(SKILLS / "osp-triage" / "references" / "osp-dispatch.md")
    assert "## Orca handoff" in am
    assert "# OSP Dispatch (Orca adapter)" in dispatch
    assert "direct mode" not in dispatch.lower()


def test_one_session_window_handles_one_item():
    """Every handoff opens a fresh window; a window never carries a second item."""

    def norm(path: Path) -> str:
        return " ".join(read(path).split())

    surfaces = (
        ROLES / "am" / "SKILL.md",
        ROLES / "pm" / "SKILL.md",
        SKILLS / "osp-triage" / "references" / "osp-dispatch.md",
        SKILLS / "osp-workflow" / "protocol.md",
        ADAPTER,
    )
    for path in surfaces:
        text = norm(path)
        assert "One session window handles one work item" in text, path
        assert "second item" in text, path
        assert "--chat new" in text, path


def test_relay_tests_are_gone():
    assert not (REPO / "tests" / "test_osp_pm_mode_split.py").exists()
    assert not (REPO / "tests" / "test_osp_am_direct_bot_handoff.py").exists()


def test_historical_mode_documents_carry_the_superseded_note():
    # Only committed documents: docs/research/ is machine-local and ignored.
    noted = (
        "docs/adr/2026-12-08-direct-client-qa.md",
        "docs/adr/2026-12-09-pm-front-relay.md",
        "docs/adr/2026-12-10-super-agent-worker-layer.md",
        "docs/specs/2026-12-08-direct-client-qa.md",
        "docs/specs/2026-12-08-default-direct.md",
        "docs/specs/2026-12-09-pm-front-relay.md",
        "docs/specs/2026-12-09-am-direct-bot-handoff.md",
        "docs/specs/2026-12-10-orca-native-placement-self-check.md",
        "docs/specs/2026-12-10-super-agent-worker-layer.md",
        "docs/specs/2026-12-11-pm-mode-split.md",
    )
    for rel in noted:
        assert "Superseded in part (2026-12-12, K108)" in read(REPO / rel), rel
