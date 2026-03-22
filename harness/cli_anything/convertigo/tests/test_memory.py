"""Tests mémoire LESSONS (sans fichier réel si absent)."""

from pathlib import Path

import pytest

from cli_anything.convertigo.core import memory as memory_mod


def test_tokenize_overlap():
    err = "Plugin convertigo could not resolve dependency mavenLocal"
    lessons = Path("/tmp/nonexistent-lessons.md")
    # Pas de fichier : liste vide
    assert memory_mod.suggest_lessons_for_error(err, None) == []


def test_split_blocks():
    text = """# Header

## 2025-01-01 — Titre
body line one
body line two

## 2025-02-02 — Autre
- **Correctif** : `./gradlew tasks`
plugin gradle
"""
    # accès via suggest avec fichier temporaire
    import tempfile

    with tempfile.NamedTemporaryFile(mode="w", suffix=".md", delete=False, encoding="utf-8") as f:
        f.write(text)
        p = Path(f.name)
    try:
        err = "plugin gradle failed"
        out = memory_mod.suggest_lessons_for_error(err, p, max_results=5)
        assert len(out) >= 1
        assert any("Autre" in o["title"] for o in out)
        assert all("correctif" in o for o in out)
    finally:
        p.unlink(missing_ok=True)
