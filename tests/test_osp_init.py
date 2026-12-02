"""osp:init contract tests (C1, C2, C4): kanban bootstrap + capability rescan."""

import contextlib
import io
import json
from pathlib import Path

import pytest

from scripts import osp_board, osp_init


def _tree(tmp_path):
    """Minimal project + fake home (one user skill) + fake APPDATA."""
    project = tmp_path / "project"
    project.mkdir()
    home = tmp_path / "home"
    _skill(home, "demo")
    appdata = tmp_path / "appdata"
    appdata.mkdir()
    return project, home, appdata


def _skill(home, name):
    path = home / ".trae-cn" / "skills" / name / "SKILL.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        f"---\nname: {name}\ndescription: '{name} helper'\n---\n\n# {name}\n",
        encoding="utf-8",
    )
    return path


def _run_init(monkeypatch, project, home, appdata):
    """Run init against the fixture and return its stdout."""
    monkeypatch.setenv("TRAE_PROJECT_DIR", str(project))
    monkeypatch.setenv("APPDATA", str(appdata))
    monkeypatch.setattr(Path, "home", lambda: home)
    stdout = io.StringIO()
    with contextlib.redirect_stdout(stdout):
        osp_init.main()
    return stdout.getvalue()


def test_missing_board_is_bootstrapped_as_the_canonical_empty_board(tmp_path, monkeypatch):
    project, home, appdata = _tree(tmp_path)
    board = project / ".osp" / "kanban.md"
    assert not board.exists()

    _run_init(monkeypatch, project, home, appdata)

    assert board.is_file()
    assert board.read_text(encoding="utf-8") == osp_board.render([])
    # Regression guard: the rest of the state directory still lands.
    assert (project / ".osp" / "state.md").is_file()
    assert (project / ".osp" / "ledger.jsonl").is_file()


def test_existing_board_is_never_overwritten(tmp_path, monkeypatch):
    project, home, appdata = _tree(tmp_path)
    row, err = osp_board.add(str(project), "keep me")
    assert err is None
    board = project / ".osp" / "kanban.md"
    before = board.read_bytes()

    _run_init(monkeypatch, project, home, appdata)
    _run_init(monkeypatch, project, home, appdata)

    assert board.read_bytes() == before
    assert "| K1 | keep me | feature | backlog |" in board.read_text(encoding="utf-8")


def test_capability_table_is_rescanned_on_every_run(tmp_path, monkeypatch):
    project, home, appdata = _tree(tmp_path)
    _run_init(monkeypatch, project, home, appdata)
    table = project / ".osp" / "capabilities.md"
    first = table.read_text(encoding="utf-8")

    _skill(home, "zotero")
    _run_init(monkeypatch, project, home, appdata)
    second = table.read_text(encoding="utf-8")

    assert second != first
    assert "skill:zotero (user)" in second


@pytest.mark.parametrize("mode", ["ARMED", "OBSERVING"])
def test_reinitialization_prints_the_preserved_effective_mode(
    tmp_path, monkeypatch, mode
):
    project, home, appdata = _tree(tmp_path)
    contract = project / ".osp" / "contract.json"
    contract.parent.mkdir()
    contract.write_text(json.dumps({"mode": mode}), encoding="utf-8")
    before = contract.read_bytes()

    output = _run_init(monkeypatch, project, home, appdata)

    assert f"- Enforcement mode: {mode}" in output
    assert contract.read_bytes() == before


def test_first_initialization_prints_the_default_observing_mode(tmp_path, monkeypatch):
    project, home, appdata = _tree(tmp_path)

    output = _run_init(monkeypatch, project, home, appdata)

    assert "- Enforcement mode: OBSERVING" in output


def test_mermaid_graph_disambiguates_colliding_directory_ids():
    graph = osp_init.mermaid_graph("project", [("a-b", []), ("a_b", [])])

    assert '  ROOT --> a_b["a-b (0 items)"]' in graph
    assert '  ROOT --> a_b2["a_b (0 items)"]' in graph


def test_mermaid_graph_escapes_quotes_in_root_and_directory_labels():
    graph = osp_init.mermaid_graph('repo"name', [('dir"name', [])])

    assert '  ROOT["repo#quot;name"]' in graph
    assert '  ROOT --> dir_name["dir#quot;name (0 items)"]' in graph


def test_mermaid_graph_reserves_the_root_node_id():
    graph = osp_init.mermaid_graph("project", [("ROOT", [])])

    assert '  ROOT["project"]' in graph
    assert '  ROOT --> ROOT2["ROOT (0 items)"]' in graph


def test_lazy_directories_are_not_precreated(tmp_path, monkeypatch):
    project, home, appdata = _tree(tmp_path)

    _run_init(monkeypatch, project, home, appdata)

    assert not (project / ".osp" / "roles").exists()
    assert not (project / ".osp" / "bootstrap").exists()
