"""Tests Sequence-Test-Runner."""

from pathlib import Path

from cli_anything.convertigo.core import tester as tester_mod


def _minimal_project(tmp: Path, name: str = "TestProj") -> Path:
    (tmp / "c8oProject.yaml").write_text(
        f"""↑convertigo: 8.4.0
↓{name} [core.Project]:
  comment: test
""",
        encoding="utf-8",
    )
    return tmp


def test_no_tests_dir_ok(tmp_path: Path):
    _minimal_project(tmp_path)
    r = tester_mod.run_project_tests(tmp_path, execute=False)
    assert r["ok"] is True
    assert r["summary"]["files"] == 0


def test_validate_only_skips_without_mock(tmp_path: Path):
    root = _minimal_project(tmp_path)
    td = root / "_c8oProject" / "tests"
    td.mkdir(parents=True)
    (td / "a.test.yaml").write_text(
        """sequence: seq1
input: {}
expected: {}
""",
        encoding="utf-8",
    )
    r = tester_mod.run_project_tests(root, execute=False)
    assert r["summary"]["skipped"] == 1
    assert r["summary"]["passed"] == 0
    assert r["ok"] is True


def test_mock_passes(tmp_path: Path):
    root = _minimal_project(tmp_path)
    td = root / "_c8oProject" / "tests"
    td.mkdir(parents=True)
    fix = td / "fixtures"
    fix.mkdir()
    (fix / "resp.json").write_text(
        '{"sqlHits":[],"restHits":[],"merged":[]}',
        encoding="utf-8",
    )
    (td / "gs.test.yaml").write_text(
        """sequence: global_search
input:
  query: "x"
expected:
  sqlHits: []
  restHits: []
  merged: []
assertions:
  - "len(result.get('merged', [])) == 0"
meta:
  mock_response_file: fixtures/resp.json
""",
        encoding="utf-8",
    )
    r = tester_mod.run_project_tests(root, execute=False)
    assert r["summary"]["passed"] == 1
    assert r["ok"] is True


def test_mock_expected_mismatch(tmp_path: Path):
    root = _minimal_project(tmp_path)
    td = root / "_c8oProject" / "tests"
    td.mkdir(parents=True)
    fix = td / "fixtures"
    fix.mkdir()
    (fix / "resp.json").write_text('{"sqlHits":[1]}', encoding="utf-8")
    (td / "bad.test.yaml").write_text(
        """sequence: s
input: {}
expected:
  sqlHits: []
meta:
  mock_response_file: fixtures/resp.json
""",
        encoding="utf-8",
    )
    r = tester_mod.run_project_tests(root, execute=False)
    assert r["summary"]["failed"] == 1
    assert r["ok"] is False


def test_invalid_yaml_fails(tmp_path: Path):
    root = _minimal_project(tmp_path)
    td = root / "_c8oProject" / "tests"
    td.mkdir(parents=True)
    (td / "bad.test.yaml").write_text(
        "sequence: only",
        encoding="utf-8",
    )
    r = tester_mod.run_project_tests(root, execute=False)
    assert r["summary"]["failed"] == 1
    assert r["ok"] is False
