"""osp:init contract tests (C1, C2, C4): kanban bootstrap + capability rescan."""

import contextlib
import io
import json
import re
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
    full = json.loads(
        (project / ".osp" / "capabilities-full.json").read_text(
            encoding="utf-8"))
    assert "zotero" in full["trae"]["skills"]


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


def _architecture_mermaid(project):
    """The mermaid block of the generated architecture digest."""
    text = (project / ".osp" / "context" / "architecture.md").read_text(
        encoding="utf-8")
    return text.split("```mermaid", 1)[1].split("```", 1)[0]


def _mermaid_nodes(graph):
    """(node_id, label) pairs declared in the graph."""
    return re.findall(r'(\w+)\["([^"]*)"\]', graph)


def test_mermaid_graph_disambiguates_colliding_directory_ids(tmp_path, monkeypatch):
    project, home, appdata = _tree(tmp_path)
    (project / "a-b").mkdir()
    (project / "a_b").mkdir()

    _run_main(monkeypatch, project, home, appdata)

    graph = _architecture_mermaid(project)
    nodes = _mermaid_nodes(graph)
    ids = [node_id for node_id, _label in nodes]
    assert len(ids) == len(set(ids))
    labels = [label for _node_id, label in nodes]
    assert any(label.startswith("a-b (") for label in labels)
    assert any(label.startswith("a_b (") for label in labels)


def test_mermaid_graph_escapes_quotes_in_root_and_directory_labels(
        tmp_path, monkeypatch):
    project, home, appdata = _tree(tmp_path)
    try:
        (project / 'dir"name').mkdir()
    except OSError:
        # Windows forbids '"' in file names; exercise the public renderer.
        graph = osp_init.mermaid_graph('repo"name', [('dir"name', [])])
        assert any(label == "repo#quot;name"
                   for _node_id, label in _mermaid_nodes(graph))
    else:
        _run_main(monkeypatch, project, home, appdata)
        graph = _architecture_mermaid(project)

    nodes = _mermaid_nodes(graph)
    assert any("dir#quot;name" in label for _node_id, label in nodes)
    # every double quote is a label delimiter, never raw label content
    assert graph.count('"') == 2 * len(nodes)


def test_mermaid_graph_reserves_the_root_node_id(tmp_path, monkeypatch):
    project, home, appdata = _tree(tmp_path)
    (project / "ROOT").mkdir()

    _run_main(monkeypatch, project, home, appdata)

    graph = _architecture_mermaid(project)
    nodes = _mermaid_nodes(graph)
    ids = [node_id for node_id, _label in nodes]
    assert len(ids) == len(set(ids))
    root_ids = [node_id for node_id, label in nodes if label == project.name]
    assert root_ids == ["ROOT"]
    dir_nodes = [(node_id, label) for node_id, label in nodes
                 if label.startswith("ROOT (")]
    assert len(dir_nodes) == 1
    assert dir_nodes[0][0] != "ROOT"


def test_role_worklogs_are_seeded_from_the_bundle(tmp_path, monkeypatch):
    project, home, appdata = _tree(tmp_path)
    bundle = Path(osp_init.__file__).resolve().parents[1]
    bundled = sorted(path.parent.name
                     for path in (bundle / "roles").glob("*/SOUL.md"))

    _run_init(monkeypatch, project, home, appdata)

    seeded = sorted(path.parent.name for path in
                    (project / ".osp" / "roles").glob("*/worklog.jsonl"))
    assert seeded == bundled
    for role in bundled:
        worklog = project / ".osp" / "roles" / role / "worklog.jsonl"
        assert worklog.read_text(encoding="utf-8") == ""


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
    assert "contract" in output
    assert "untouched" in output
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
    text = (repo / "skills" / "osp-init" / "SKILL.md").read_text(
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
    for keywords in (
        ("source files",),
        ("overwrite",),
        ("auto-install", "hooks"),
        ("dependency",),
        ("directory map",),
        ("read-only",),
    ):
        for keyword in keywords:
            assert keyword in text
    assert "Do not recommend `/osp-arm`" in text
    assert "osp_root" in text
    assert "../../scripts/osp_init.py" in text
    assert "--root" in text


def test_gitignore_gets_only_the_single_managed_block(tmp_path, monkeypatch):
    project, home, appdata = _tree(tmp_path)
    gitignore = project / ".gitignore"
    assert not gitignore.exists()

    output, code = _run_main(monkeypatch, project, home, appdata)

    assert code == 0
    assert gitignore.read_text(encoding="utf-8") == (
        "\n".join(osp_init.GITIGNORE_BLOCK) + "\n")
    written_line = next(line for line in output.splitlines()
                        if line.startswith("- Written: "))
    assert ".gitignore (project root)" in written_line


def test_gitignore_appends_the_block_and_preserves_user_content(
        tmp_path, monkeypatch):
    project, home, appdata = _tree(tmp_path)
    gitignore = project / ".gitignore"
    gitignore.write_text(".venv/\n  build/  \n", encoding="utf-8")

    _run_main(monkeypatch, project, home, appdata)

    text = gitignore.read_text(encoding="utf-8")
    assert text.startswith(".venv/\n  build/  \n")
    assert text.splitlines()[-len(osp_init.GITIGNORE_BLOCK):] == list(
        osp_init.GITIGNORE_BLOCK)
    assert text.splitlines().count(">> OSP Plugin") == 1


def test_gitignore_replaces_the_legacy_block(tmp_path, monkeypatch):
    project, home, appdata = _tree(tmp_path)
    gitignore = project / ".gitignore"
    legacy = "\n".join([osp_init.LEGACY_GITIGNORE_HEADER]
                       + list(osp_init.LEGACY_GITIGNORE_LINES)) + "\n"
    gitignore.write_text(".venv/\n\n" + legacy, encoding="utf-8")

    _run_init(monkeypatch, project, home, appdata)

    assert gitignore.read_text(encoding="utf-8").splitlines() == (
        [".venv/", ""] + list(osp_init.GITIGNORE_BLOCK))
    migrated = gitignore.read_bytes()
    _run_init(monkeypatch, project, home, appdata)
    assert gitignore.read_bytes() == migrated


def test_gitignore_upgrades_the_superseded_whole_directory_block(
        tmp_path, monkeypatch):
    project, home, appdata = _tree(tmp_path)
    gitignore = project / ".gitignore"
    gitignore.write_text(
        ".venv/\n\n" + "\n".join(osp_init.GITIGNORE_V2_BLOCK) + "\n",
        encoding="utf-8")

    _run_init(monkeypatch, project, home, appdata)

    assert gitignore.read_text(encoding="utf-8").splitlines() == (
        [".venv/", ""] + list(osp_init.GITIGNORE_BLOCK))


def test_a_standalone_osp_line_is_reported_and_never_removed(
        tmp_path, monkeypatch):
    project, home, appdata = _tree(tmp_path)
    gitignore = project / ".gitignore"
    gitignore.write_text(".osp/\n", encoding="utf-8")

    output = _run_init(monkeypatch, project, home, appdata)

    assert "gitignore warning" in output
    lines = gitignore.read_text(encoding="utf-8").splitlines()
    assert lines[0] == ".osp/"
    assert list(osp_init.GITIGNORE_BLOCK) in [lines[i:i + len(
        osp_init.GITIGNORE_BLOCK)] for i in range(len(lines))]


def test_config_json_is_created_once_and_preserved(tmp_path, monkeypatch):
    project, home, appdata = _tree(tmp_path)

    _run_init(monkeypatch, project, home, appdata)
    config = project / ".osp" / "config.json"
    data = json.loads(config.read_text(encoding="utf-8"))
    assert data["project_id"] == project.name
    assert Path(data["osp_root"]).is_dir()
    before = config.read_bytes()

    output = _run_init(monkeypatch, project, home, appdata)

    assert config.read_bytes() == before
    preserved_line = next(line for line in output.splitlines()
                          if line.startswith("- Preserved: "))
    assert "config.json" in preserved_line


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
