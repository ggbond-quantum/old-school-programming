"""Cleanup planner/apply tests for scripts/osp_cleanup.py."""

from scripts import osp_cleanup


def write(path):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("x", encoding="utf-8")


def make_root(tmp_path):
    root = tmp_path / "repo"
    for relative in (
        "docs/specs/x.md",
        "roles/engineer/role.toml",
        ".osp/roles/engineer/worklog.jsonl",
        ".osp/kanban.md",
        ".osp/context/architecture.md",
        ".osp/context/graphs/g.md",
        ".osp/context/metrics/m.json",
        "build/out.txt",
        "plugin/p.txt",
        ".osp/role-server.log",
        ".screenshots/s.png",
        ".osp/roles.db",
    ):
        write(root / relative)
    return root


def rows_by_path(report):
    return {row["path"]: row for row in report["rows"]}


def test_plan_lists_generated_and_protected_without_deleting(tmp_path):
    root = make_root(tmp_path)
    report = osp_cleanup.plan(root)
    rows = rows_by_path(report)
    assert rows[".osp/context/graphs"]["action"] == "delete"
    assert rows["build"]["action"] == "delete"
    assert rows["docs"]["action"] == "keep"
    assert rows[".osp/roles"]["action"] == "keep"
    assert rows[".osp/roles.db"]["action"] == "keep"
    assert (root / "build" / "out.txt").is_file()


def test_apply_deletes_generated_and_keeps_protected(tmp_path):
    root = make_root(tmp_path)
    result, error = osp_cleanup.apply(root)
    assert error is None
    assert not (root / "build").exists()
    assert not (root / "plugin").exists()
    assert not (root / ".osp" / "context" / "graphs").exists()
    assert not (root / ".osp" / "context" / "metrics").exists()
    assert not (root / ".osp" / "role-server.log").exists()
    assert not (root / ".screenshots").exists()
    assert (root / "docs" / "specs" / "x.md").is_file()
    assert (root / "roles" / "engineer" / "role.toml").is_file()
    assert (root / ".osp" / "roles" / "engineer" / "worklog.jsonl").is_file()
    assert (root / ".osp" / "kanban.md").is_file()
    assert (root / ".osp" / "context" / "architecture.md").is_file()
    assert (root / ".osp" / "roles.db").is_file()


def test_frozen_db_needs_the_explicit_opt_in(tmp_path):
    root = make_root(tmp_path)
    result, error = osp_cleanup.apply(root, include_frozen_db=True)
    assert error is None
    assert not (root / ".osp" / "roles.db").exists()


def test_outside_root_is_refused(tmp_path, monkeypatch):
    root = make_root(tmp_path)
    outside = tmp_path / "outside"
    outside.mkdir()
    (outside / "file.txt").write_text("keep", encoding="utf-8")
    monkeypatch.setattr(osp_cleanup, "GENERATED", ("../outside",))
    result, error = osp_cleanup.apply(root)
    assert result is None
    assert "outside the root" in error
    assert (outside / "file.txt").is_file()


def test_cli_plan_and_apply(tmp_path, capsys):
    root = make_root(tmp_path)
    assert osp_cleanup.main(["plan", "--root", str(root)]) == 0
    output = capsys.readouterr().out
    assert "cleanup plan" in output
    assert (root / "build").is_dir()

    assert osp_cleanup.main(["apply", "--root", str(root)]) == 0
    assert "cleanup applied" in capsys.readouterr().out
    assert not (root / "build").exists()
