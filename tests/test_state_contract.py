"""State.md contract: the hook preserves enforcement and health rows."""

from scripts import osp_hook


def test_update_state_keeps_enforcement_and_health(tmp_path):
    osp = tmp_path / ".osp"
    osp.mkdir()
    (osp / "state.md").write_text(
        "# OSP state\n\n"
        "| Current task | K1 |\n"
        "| Last action | - |\n"
        "| Next step | (pending) |\n"
        "| Steps | 3 |\n",
        encoding="utf-8",
    )

    osp_hook.update_state(str(tmp_path), "PostToolUse", "Edit", ["a.md"])

    text = (osp / "state.md").read_text(encoding="utf-8")
    assert "| Enforcement | OBSERVING |" in text
    assert "| Health | (pending) |" in text
    assert "| Steps | 4 |" in text
