"""Watchdog checks, circuit, health, and failure-recording tests."""

import json
import shutil
import subprocess

from scripts import osp_attention, osp_board, osp_docs_index, osp_watchdog

NOW = "2026-12-03T12:00:00+08:00"


def git(root, *args, check=True):
    return subprocess.run(["git", *args], cwd=root, check=check,
                          capture_output=True, text=True)


def commit_without_hooks(root, message):
    empty = root.parent / "empty-hooks"
    empty.mkdir(exist_ok=True)
    git(root, "-c", "core.hooksPath=" + empty.as_posix(), "commit", "-m",
        message)


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def ticket(ticket_id, item, ts="2026-12-02T10:00:00+08:00",
           reversibility="two-way", status="open"):
    return {
        "ts": ts, "event": "opened", "id": ticket_id, "item": item,
        "type": "product", "human_required": True,
        "reversibility": reversibility, "question": "Question?",
        "options": [], "recommendation": "answer", "evidence": [],
        "blast_radius": "none", "deadline": None, "default_action": "block",
        "requester": "am", "channel": "am_chat", "status": status,
    }


def make_repo(tmp_path):
    root = tmp_path / "repo"
    root.mkdir()
    git(root, "init", "-b", "main")
    git(root, "config", "user.name", "Test")
    git(root, "config", "user.email", "test@example.com")
    git(root, "config", "commit.gpgsign", "false")
    write(root / "docs" / "specs" / "note.md",
          "---\nid: spec-note\ntype: spec\nwork_item: K1\nstatus: draft\n"
          "owner: pm\ncreated: 2026-12-02\n---\n\n# Note\n")
    osp_board.save(root, [
        {"id": "K1", "task": "Done", "type": "feature", "status": "done",
         "primary_doc": "docs/specs/note.md", "updated": "2026-12-02T11:00:00",
         "note": "", "parent": ""},
        {"id": "K2", "task": "Doing", "type": "feature", "status": "doing",
         "primary_doc": "docs/specs/note.md", "updated": "2026-12-02T11:00:00",
         "note": "", "parent": ""},
    ])
    write(root / ".osp" / "inbox.jsonl", json.dumps(ticket("D1", "K1")) + "\n")
    write(root / ".osp" / "state.md",
          "# OSP state\n\n| Current task | K1 custom |\n"
          "| Last action | custom |\n| Next step | custom |\n"
          "| Steps | 7 |\n| Enforcement | OBSERVING |\n"
          "| Health | old |\n")
    osp_docs_index.rebuild(root)
    git(root, "add", "-A")
    commit_without_hooks(root, "init")
    hooks = root / ".git" / "hooks"
    for name in ("pre-commit", "commit-msg", "post-commit"):
        write(hooks / name,
              "#!/bin/sh\npython scripts/osp_commit_gate.py --stage %s\n" % name)
    write(root / ".osp" / "commit-history" / "20261202T100000Z-engineer.json",
          "{}")
    ledger = tmp_path / "attention.jsonl"
    _, error = osp_attention.reserve(root, "proj-a", "K1", "D1",
                                     ledger=str(ledger))
    assert error is None
    return root, ledger


def check(root, ledger, **kwargs):
    return osp_watchdog.check(root, now=NOW, ledger=str(ledger), **kwargs)


def test_report_shape_and_clean_checks(tmp_path):
    root, ledger = make_repo(tmp_path)
    report = check(root, ledger)
    assert report["circuit"] == "normal"
    assert report["summary"]["fail"] == 0
    names = {item["name"] for item in report["checks"]}
    assert {"gate", "docs_index", "front_matter", "kanban", "attention",
            "gate_bypass", "mainline"} <= names


def test_uninstalled_gate_is_skipped_and_does_not_freeze(tmp_path):
    root, ledger = make_repo(tmp_path)
    for name in ("pre-commit", "commit-msg", "post-commit"):
        (root / ".git" / "hooks" / name).unlink()

    report = check(root, ledger)

    gate = next(item for item in report["checks"] if item["name"] == "gate")
    assert gate["status"] == "skip"
    bypass = next(item for item in report["checks"]
                  if item["name"] == "gate_bypass")
    assert bypass["status"] == "skip"
    assert report["circuit"] == "normal"


def test_custom_hooks_without_the_osp_gate_are_skipped(tmp_path):
    root, ledger = make_repo(tmp_path)
    for name in ("pre-commit", "commit-msg", "post-commit"):
        write(root / ".git" / "hooks" / name, "#!/bin/sh\necho custom\n")

    report = check(root, ledger)

    gate = next(item for item in report["checks"] if item["name"] == "gate")
    assert gate["status"] == "skip"
    assert report["circuit"] == "normal"


def test_non_git_project_skips_the_gate_check(tmp_path):
    root = tmp_path / "plain"
    root.mkdir()

    gate = osp_watchdog.check_gate(root)

    assert gate["status"] == "skip"


def test_non_git_project_has_no_failing_checks(tmp_path):
    root = tmp_path / "plain"
    root.mkdir()

    report = osp_watchdog.check(
        root, now=NOW, ledger=str(tmp_path / "attention.jsonl"))

    assert report["summary"]["fail"] == 0
    assert report["circuit"] == "normal"
    mainline = next(item for item in report["checks"]
                    if item["name"] == "mainline")
    assert mainline["status"] == "skip"


def test_missing_docs_index_without_docs_is_ok(tmp_path):
    root, ledger = make_repo(tmp_path)
    shutil.rmtree(root / "docs")
    (root / ".osp" / "docs" / "index.jsonl").unlink()

    report = check(root, ledger)

    docs = next(item for item in report["checks"]
                if item["name"] == "docs_index")
    assert docs["status"] == "ok"
    assert report["circuit"] == "normal"


def test_missing_docs_index_with_docs_warns_and_repair_rebuilds(tmp_path):
    root, ledger = make_repo(tmp_path)
    (root / ".osp" / "docs" / "index.jsonl").unlink()

    report = check(root, ledger)
    docs = next(item for item in report["checks"]
                if item["name"] == "docs_index")
    assert docs["status"] == "warn"
    assert report["circuit"] == "normal"

    report = check(root, ledger, repair=True)
    assert report["repairs"]
    assert any("docs" in repair for repair in report["repairs"])
    docs = next(item for item in report["checks"]
                if item["name"] == "docs_index")
    assert docs["status"] == "ok"


def test_unrelated_front_matter_is_legacy_not_invalid(tmp_path):
    root, ledger = make_repo(tmp_path)
    write(root / "docs" / "adr" / "0001-choice.md",
          "---\ntitle: Choice\ndate: 2026-12-02\n---\n\n# Choice\n")
    osp_docs_index.rebuild(root)

    report = check(root, ledger)

    front_matter = next(item for item in report["checks"]
                        if item["name"] == "front_matter")
    assert front_matter["status"] == "warn"


def test_gate_offline_freezes_and_strict_exits_one(tmp_path, capsys):
    root, ledger = make_repo(tmp_path)
    (root / ".git" / "hooks" / "pre-commit").unlink()
    report = check(root, ledger)
    assert report["circuit"] == "frozen"
    assert next(item for item in report["checks"]
                if item["name"] == "gate")["status"] == "fail"
    code = osp_watchdog.main([
        "check", "--strict", "--json", "--now", NOW, "--ledger", str(ledger),
        "--root", str(root),
    ])
    assert code == 1
    assert "frozen" in capsys.readouterr().out


def test_sad_front_matter_accepts_type_and_version_only(tmp_path):
    root, ledger = make_repo(tmp_path)
    write(root / "docs" / "sad" / "index.md",
          "---\ntype: sad\nversion: 0.3.1\napplies_to: 0.3.1\n---\n\n# SAD\n")
    osp_docs_index.rebuild(root)

    report = check(root, ledger)
    front_matter = next(item for item in report["checks"]
                        if item["name"] == "front_matter")
    assert front_matter["status"] == "ok"


def test_echo_hook_does_not_count_as_gate_online(tmp_path):
    root, ledger = make_repo(tmp_path)
    write(root / ".git" / "hooks" / "pre-commit",
          "#!/bin/sh\necho osp_commit_gate\n")

    report = check(root, ledger)
    gate_check = next(item for item in report["checks"]
                      if item["name"] == "gate")
    assert gate_check["status"] == "fail"
    assert report["circuit"] == "frozen"


def test_sad_front_matter_requires_type_and_version(tmp_path):
    root, ledger = make_repo(tmp_path)
    write(root / "docs" / "sad" / "index.md",
          "---\nversion: 0.3.1\napplies_to: 0.3.1\n---\n\n# SAD\n")
    osp_docs_index.rebuild(root)

    report = check(root, ledger)
    front_matter = next(item for item in report["checks"]
                        if item["name"] == "front_matter")
    assert front_matter["status"] == "fail"


def test_docs_drift_degrades_and_repair_writes_health(tmp_path):
    root, ledger = make_repo(tmp_path)
    write(root / "docs" / "specs" / "note.md",
          "---\nid: spec-note\ntype: spec\nwork_item: K1\nstatus: draft\n"
          "owner: pm\ncreated: 2026-12-02\n---\n\n# Changed\n")
    report = check(root, ledger)
    assert report["circuit"] == "degraded"
    assert next(item for item in report["checks"]
                if item["name"] == "docs_index")["status"] == "fail"

    report = check(root, ledger, repair=True, write=True)
    assert report["repairs"]
    assert any("docs" in repair for repair in report["repairs"])
    assert report["circuit"] == "normal"
    state = (root / ".osp" / "state.md").read_text(encoding="utf-8")
    assert "| Current task | K1 custom |" in state
    assert "| Enforcement | OBSERVING |" in state
    assert "watchdog: normal" in state


def test_queue_over_six_degrades(tmp_path):
    root, ledger = make_repo(tmp_path)
    events = [ticket("D%d" % number, "K%d" % number) for number in range(1, 8)]
    write(root / ".osp" / "inbox.jsonl",
          "\n".join(json.dumps(event) for event in events) + "\n")
    report = check(root, ledger)
    attention = next(item for item in report["checks"]
                     if item["name"] == "attention")
    assert attention["status"] == "warn"
    assert report["circuit"] == "degraded"


def test_one_way_ticket_older_than_48h_freezes(tmp_path):
    root, ledger = make_repo(tmp_path)
    write(root / ".osp" / "inbox.jsonl",
          json.dumps(ticket("D1", "K1", ts="2026-11-29T10:00:00+08:00",
                            reversibility="one-way")) + "\n")
    report = check(root, ledger)
    assert report["circuit"] == "frozen"


def test_record_failures_appends_once_per_day(tmp_path):
    root, ledger = make_repo(tmp_path)
    write(root / "docs" / "specs" / "note.md",
          "---\nid: spec-note\ntype: spec\nwork_item: K1\nstatus: draft\n"
          "owner: pm\ncreated: 2026-12-02\n---\n\n# Changed\n")
    first = check(root, ledger, record=True)
    assert first["recorded"]
    path = root / ".osp" / "failures.jsonl"
    lines = [json.loads(line) for line in path.read_text(
        encoding="utf-8").splitlines() if line.strip()]
    assert lines[0]["class"] == "docs_index_drift"
    assert lines[0]["owner"] == "am"
    check(root, ledger, record=True)
    again = [line for line in path.read_text(encoding="utf-8").splitlines()
             if line.strip()]
    assert len(again) == len(lines)


def test_gate_bypass_warns_without_archives(tmp_path):
    root, ledger = make_repo(tmp_path)
    (root / ".osp" / "commit-history" / "20261202T100000Z-engineer.json").unlink()
    report = check(root, ledger)
    bypass = next(item for item in report["checks"]
                  if item["name"] == "gate_bypass")
    assert bypass["status"] == "warn"
    assert report["circuit"] == "normal"


def test_attention_fallback_records_ledger_unwritable(tmp_path, monkeypatch):
    root, _ = make_repo(tmp_path)
    # A regular file where the home directory should be makes the global
    # ledger unwritable, forcing the project-local fallback.
    home = tmp_path / "home-is-a-file"
    home.write_text("not a directory", encoding="utf-8")
    monkeypatch.setenv("USERPROFILE", str(home))
    monkeypatch.setenv("HOME", str(home))

    report = osp_watchdog.check(root, now=NOW, record=True)

    attention = next(item for item in report["checks"]
                     if item["name"] == "attention")
    assert attention["status"] == "warn"
    assert attention["data"]["fallback"] is True
    path = root / ".osp" / "failures.jsonl"
    records = [json.loads(line) for line in path.read_text(
        encoding="utf-8").splitlines() if line.strip()]
    assert any(record["class"] == "ledger_unwritable" for record in records)


def test_two_confirmed_bypasses_freeze(tmp_path):
    root, ledger = make_repo(tmp_path)
    write(root / ".osp" / "failures.jsonl",
          "\n".join(json.dumps({
              "ts": "2026-12-03T08:00:00+08:00", "class": "gate_bypass",
              "item": "", "detail": "confirmed", "owner": "am",
              "response": "audit",
          }) for _ in range(2)) + "\n")
    report = check(root, ledger)
    assert report["circuit"] == "frozen"
