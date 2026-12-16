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
    output, _code = _run_main(monkeypatch, project, home, appdata)
    return output


def _run_main(monkeypatch, project, home, appdata, argv=()):
    """Run init with optional argv and return (stdout, exit code)."""
    monkeypatch.setenv("TRAE_PROJECT_DIR", str(project))
    monkeypatch.setenv("APPDATA", str(appdata))
    monkeypatch.setattr(Path, "home", lambda: home)
    stdout = io.StringIO()
    with contextlib.redirect_stdout(stdout):
        code = osp_init.main(list(argv))
    return stdout.getvalue(), code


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


def test_capability_inventory_is_rescanned_on_every_run(tmp_path, monkeypatch):
    project, home, appdata = _tree(tmp_path)
    _run_init(monkeypatch, project, home, appdata)
    table = project / ".osp" / "capabilities.md"
    first = table.read_text(encoding="utf-8")

    _skill(home, "zotero")
    _run_init(monkeypatch, project, home, appdata)
    second = table.read_text(encoding="utf-8")

    assert second != first
    assert "| Trae / Trae CN | `~/.trae-cn` | yes | 2 | 0 | 0 |" in second
    assert "- installed skills (per-agent sum): 2" in second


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


def test_no_git_does_not_claim_a_git_summary(tmp_path, monkeypatch):
    project, home, appdata = _tree(tmp_path)

    output, code = _run_main(monkeypatch, project, home, appdata)

    assert code == 0
    assert "distilled into .osp/context/git-summary.md" not in output
    assert "no git repository" in output
    assert not (project / ".osp" / "context" / "git-summary.md").exists()


def test_corrupt_contract_is_preserved_and_reported(tmp_path, monkeypatch):
    project, home, appdata = _tree(tmp_path)
    contract = project / ".osp" / "contract.json"
    contract.parent.mkdir()
    contract.write_text("{not json", encoding="utf-8")
    before = contract.read_bytes()

    output, code = _run_main(monkeypatch, project, home, appdata)

    assert code == 0
    assert "contract unreadable; left untouched; mode unverified" in output
    assert contract.read_bytes() == before


def test_bom_contract_is_read_without_rewriting(tmp_path, monkeypatch):
    project, home, appdata = _tree(tmp_path)
    contract = project / ".osp" / "contract.json"
    contract.parent.mkdir()
    contract.write_bytes(
        b"\xef\xbb\xbf" + json.dumps({"mode": "ARMED"}).encode("utf-8"))
    before = contract.read_bytes()

    output, code = _run_main(monkeypatch, project, home, appdata)

    assert code == 0
    assert "- Enforcement mode: ARMED" in output
    assert contract.read_bytes() == before


def test_partial_install_state_is_completed(tmp_path, monkeypatch):
    project, home, appdata = _tree(tmp_path)
    osp = project / ".osp"
    osp.mkdir()
    config = osp / "config.json"
    install = osp / "install.json"
    config.write_text(json.dumps({"osp_root": str(project)}), encoding="utf-8")
    install.write_text(json.dumps({"osp_root": str(project)}), encoding="utf-8")

    output, code = _run_main(monkeypatch, project, home, appdata)

    assert code == 0
    assert "- Scenario: partial completion" in output
    assert (osp / "contract.json").is_file()
    assert (osp / "state.md").is_file()
    assert (osp / "kanban.md").is_file()
    assert config.read_text(encoding="utf-8") == json.dumps(
        {"osp_root": str(project)})
    assert install.read_text(encoding="utf-8") == json.dumps(
        {"osp_root": str(project)})


def test_osp_file_is_refused(tmp_path, monkeypatch):
    project, home, appdata = _tree(tmp_path)
    osp = project / ".osp"
    osp.write_text("keep me", encoding="utf-8")

    output, code = _run_main(monkeypatch, project, home, appdata)

    assert code == 1
    assert "refused" in output
    assert osp.read_text(encoding="utf-8") == "keep me"


def test_symlinked_osp_is_refused(tmp_path, monkeypatch):
    project, home, appdata = _tree(tmp_path)
    real = tmp_path / "real-state"
    real.mkdir()
    link = project / ".osp"
    try:
        link.symlink_to(real, target_is_directory=True)
    except (OSError, NotImplementedError):
        pytest.skip("symlinks are not available on this platform")

    output, code = _run_main(monkeypatch, project, home, appdata)

    assert code == 1
    assert "refused" in output
    assert list(real.iterdir()) == []


def test_partial_write_failure_is_reported_with_exit_zero(tmp_path, monkeypatch):
    project, home, appdata = _tree(tmp_path)
    real_open = open

    def fake_open(file, mode="r", *args, **kwargs):
        if "architecture.md" in str(file) and "w" in mode:
            raise OSError("disk full")
        return real_open(file, mode, *args, **kwargs)

    monkeypatch.setattr("builtins.open", fake_open)

    output, code = _run_main(monkeypatch, project, home, appdata)

    assert code == 0
    assert "- Failed:" in output
    assert not (project / ".osp" / "context" / "architecture.md").exists()


def test_unwritable_osp_returns_one(tmp_path, monkeypatch):
    project, home, appdata = _tree(tmp_path)

    def refuse(*_args, **_kwargs):
        raise OSError("read-only")

    monkeypatch.setattr(osp_init.os, "makedirs", refuse)

    output, code = _run_main(monkeypatch, project, home, appdata)

    assert code == 1
    assert "cannot create" in output


def test_symlink_refusal_is_exercised_without_platform_support(
        tmp_path, monkeypatch):
    project, home, appdata = _tree(tmp_path)
    monkeypatch.setattr(osp_init.os.path, "islink", lambda _path: True)

    output, code = _run_main(monkeypatch, project, home, appdata)

    assert code == 1
    assert "refused" in output


def test_empty_project_is_reported_without_topocodology(tmp_path, monkeypatch):
    project, home, appdata = _tree(tmp_path)

    output, code = _run_main(monkeypatch, project, home, appdata)

    assert code == 0
    assert "empty project" in output.lower()
    receipt = json.loads(
        (project / ".osp" / "context" / "receipt.json").read_text(
            encoding="utf-8"))
    assert receipt["empty_project"] is True
    assert "TopoCodology" not in receipt["recommended_next_action"]


def test_root_argument_overrides_the_environment(tmp_path, monkeypatch):
    project, home, appdata = _tree(tmp_path)
    other = tmp_path / "other"
    other.mkdir()
    monkeypatch.setenv("TRAE_PROJECT_DIR", str(other))
    monkeypatch.setenv("APPDATA", str(appdata))
    monkeypatch.setattr(Path, "home", lambda: home)
    stdout = io.StringIO()
    with contextlib.redirect_stdout(stdout):
        code = osp_init.main(["--root", str(project)])

    assert code == 0
    assert (project / ".osp" / "contract.json").is_file()
    assert not (other / ".osp").exists()


def test_refresh_preserves_the_state_file(tmp_path, monkeypatch):
    project, home, appdata = _tree(tmp_path)
    _run_main(monkeypatch, project, home, appdata)
    state = project / ".osp" / "state.md"
    before = state.read_bytes()

    _run_main(monkeypatch, project, home, appdata)

    assert state.read_bytes() == before


def test_skill_documents_the_six_sections_and_never_rules():
    repo = Path(__file__).resolve().parents[1]
    text = (repo / "skills" / "osp-init" / "references" / "osp-init.md").read_text(
        encoding="utf-8")
    for section in (
        "## Trigger",
        "## Preflight (required)",
        "## Procedure",
        "## Output contract",
        "## Handoff",
        "## Never",
    ):
        assert section in text
    for field in ("scenario", "written", "preserved", "skipped", "structure",
                  "boundary and check", "next"):
        assert field in text
    for rule in (
        "Do not create source files",
        "Do not overwrite existing",
        "Do not auto-install hooks",
        "Do not perform dependency analysis",
        "Do not present the directory map",
        "The checker is read-only",
    ):
        assert rule in text
    assert "Do not recommend `/osp-arm`" in text
    assert "After initialization, mention" not in text
    assert "osp_root" in text
    assert "../../scripts/osp_init.py" in text
    assert "--root" in text


def test_gitignore_is_created_with_all_osp_lines(tmp_path, monkeypatch):
    project, home, appdata = _tree(tmp_path)
    gitignore = project / ".gitignore"
    assert not gitignore.exists()

    output, code = _run_main(monkeypatch, project, home, appdata)

    assert code == 0
    lines = {line.strip()
             for line in gitignore.read_text(encoding="utf-8").splitlines()}
    assert set(osp_init.GITIGNORE_LINES) <= lines
    written_line = next(line for line in output.splitlines()
                        if line.startswith("- Written: "))
    assert ".gitignore (project root)" in written_line


def test_gitignore_appends_missing_lines_and_preserves_user_content(
        tmp_path, monkeypatch):
    project, home, appdata = _tree(tmp_path)
    gitignore = project / ".gitignore"
    # Whitespace-padded line counts as present (exact match after strip).
    gitignore.write_text(".venv/\n  .osp/state.md  \n", encoding="utf-8")

    _run_main(monkeypatch, project, home, appdata)

    text = gitignore.read_text(encoding="utf-8")
    assert text.startswith(".venv/\n  .osp/state.md  \n")
    lines = [line.strip() for line in text.splitlines()]
    for line in osp_init.GITIGNORE_LINES:
        assert lines.count(line) == 1


def test_complete_gitignore_is_a_byte_identical_noop(tmp_path, monkeypatch):
    project, home, appdata = _tree(tmp_path)
    _run_main(monkeypatch, project, home, appdata)
    gitignore = project / ".gitignore"
    before = gitignore.read_bytes()
    mtime = gitignore.stat().st_mtime_ns

    output, code = _run_main(monkeypatch, project, home, appdata)

    assert code == 0
    assert gitignore.read_bytes() == before
    assert gitignore.stat().st_mtime_ns == mtime
    preserved_line = next(line for line in output.splitlines()
                          if line.startswith("- Preserved: "))
    assert ".gitignore (project root)" in preserved_line
