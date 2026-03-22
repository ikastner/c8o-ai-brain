"""Tests unitaires (sans Gradle)."""

import os
import tempfile
from pathlib import Path

import pytest
from click.testing import CliRunner

from cli_anything.convertigo.convertigo_cli import cli
from cli_anything.convertigo.core import files as files_mod
from cli_anything.convertigo.core import project as project_mod


def _integration_root() -> Path | None:
    """Projet réel pour tests d’intégration : ``CONVERTIGO_TEST_PROJECT`` uniquement."""
    env = os.environ.get("CONVERTIGO_TEST_PROJECT")
    if not env:
        return None
    p = Path(env).expanduser().resolve()
    if (p / "c8oProject.yaml").is_file():
        return p
    return None


POC = _integration_root()


def test_parse_engine_version():
    text = "↑convertigo: 8.0.0.m006\n↓foo [core.Project]:"
    assert project_mod.parse_engine_version(text) == "8.0.0.m006"


def test_resolve_under_root_ok():
    with tempfile.TemporaryDirectory() as td:
        root = Path(td).resolve()
        p = files_mod.resolve_under_root(root, "a/b")
        assert p == (root / "a" / "b").resolve()


def test_resolve_under_root_traversal():
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        with pytest.raises(ValueError, match="hors du projet"):
            files_mod.resolve_under_root(root, "../etc/passwd")


@pytest.mark.skipif(POC is None, reason="Définir CONVERTIGO_TEST_PROJECT vers un projet avec c8oProject.yaml")
def test_info_dict_poc():
    assert POC is not None
    d = project_mod.info_dict(POC)
    assert d["c8oProject_yaml"].endswith("c8oProject.yaml")
    assert "engine_version_declared" in d
    assert "has_private_ionic" in d


@pytest.mark.skipif(POC is None, reason="CONVERTIGO_TEST_PROJECT non défini")
def test_read_c8o_yaml():
    assert POC is not None
    text = files_mod.read_text(POC, "c8oProject.yaml")
    assert "convertigo" in text.lower()


@pytest.mark.skipif(POC is None, reason="CONVERTIGO_TEST_PROJECT non défini")
def test_cli_project_info_json():
    assert POC is not None
    runner = CliRunner()
    r = runner.invoke(cli, ["--project", str(POC), "--json", "project", "info"], obj={})
    assert r.exit_code == 0
    assert "engine_version_declared" in r.output


def test_cli_engine_tasks_without_project_dir():
    """Les tâches documentées ne nécessitent pas de résoudre un projet."""
    runner = CliRunner()
    r = runner.invoke(cli, ["engine", "tasks"], obj={})
    assert r.exit_code == 0
    assert "load" in r.output
