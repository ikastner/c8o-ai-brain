"""Tests audit YAML."""

from pathlib import Path

from cli_anything.convertigo.core import audit as audit_mod
from cli_anything.convertigo.core import audit_fix as audit_fix_mod


def test_sec001_public_delete(tmp_path: Path):
    root = tmp_path / "proj"
    seq = root / "_c8oProject" / "sequences" / "bad.yaml"
    seq.parent.mkdir(parents=True)
    seq.write_text(
        """accessibility: Public
↓Sql [steps.SQLConnector-1]:
  query: |
    DELETE FROM users WHERE id = 1
""",
        encoding="utf-8",
    )
    r = audit_mod.audit_project(root)
    assert r["has_critical"] is True
    assert any(f["rule_id"] == "SEC001" for f in r["findings"])


def test_sec002_static_http_uri(tmp_path: Path):
    root = tmp_path / "proj"
    conn = root / "_c8oProject" / "connectors" / "api.yaml"
    conn.parent.mkdir(parents=True)
    conn.write_text(
        """↓Http [connectors.HttpConnector]:
  httpUri: https://api.example.com/v1
""",
        encoding="utf-8",
    )
    r = audit_mod.audit_project(root)
    assert any(f["rule_id"] == "SEC002" for f in r["findings"])


def test_apply_private(tmp_path: Path):
    root = tmp_path / "proj"
    seq = root / "_c8oProject" / "sequences" / "x.yaml"
    seq.parent.mkdir(parents=True)
    seq.write_text("accessibility: Public\n", encoding="utf-8")
    out = audit_fix_mod.apply_accessibility_private(root, "_c8oProject/sequences/x.yaml")
    assert out["ok"] is True
    assert "Private" in seq.read_text()
