import importlib.util
import json
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import pytest


ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "osp_eval_runner", ROOT / "evals" / "run_evals.py"
)
run_evals = importlib.util.module_from_spec(SPEC)
with patch("sys.stdout"):
    SPEC.loader.exec_module(run_evals)


def hook_case(case_id, expect=None):
    return {
        "id": case_id,
        "description": case_id,
        "stdin": {"session_id": case_id},
        "expect": expect or {"empty_output": True},
    }


def test_nonzero_hook_exit_is_a_case_failure(monkeypatch):
    monkeypatch.setattr(
        run_evals.subprocess,
        "run",
        lambda *args, **kwargs: SimpleNamespace(returncode=2, stdout=b"{}"),
    )

    problems, _ = run_evals.run_case(hook_case("NONZERO"))

    assert any("exit 2" in problem for problem in problems)


def test_bad_hook_results_do_not_abort_later_cases(tmp_path, monkeypatch, capsys):
    cases = [hook_case("NONZERO"), hook_case("MALFORMED"), hook_case("VALID")]
    for index, case in enumerate(cases):
        (tmp_path / f"{index}.json").write_text(json.dumps(case), encoding="utf-8")

    def fake_run(*args, **kwargs):
        case_id = json.loads(kwargs["input"])["session_id"]
        results = {
            "NONZERO": (2, b"{}"),
            "MALFORMED": (0, b"not-json"),
            "VALID": (0, b""),
        }
        returncode, stdout = results[case_id]
        return SimpleNamespace(returncode=returncode, stdout=stdout)

    monkeypatch.setattr(run_evals, "CASES_DIR", str(tmp_path))
    monkeypatch.setattr(run_evals, "BOOT_CASES", [])
    monkeypatch.setattr(run_evals.subprocess, "run", fake_run)

    with pytest.raises(SystemExit) as exit_info:
        run_evals.main()

    assert exit_info.value.code == 1
    output = capsys.readouterr().out
    assert "[FAIL] NONZERO" in output
    assert "[FAIL] MALFORMED" in output
    assert "[PASS] VALID" in output
    assert "Results: 1 passed / 2 failed" in output
