"""Mémoire LESSONS.md (c8o-ai-brain) — suggestions contextuelles après erreur Gradle."""

from __future__ import annotations

import os
import re
from pathlib import Path
from typing import Any

# Mots trop courants pour le scoring (FR + EN minimal)
_STOP = frozenset(
    """
    dans pour avec cette comme aussi plus tous les des une pas que qui par sur
    être sont été être est son le la un une de du et ou si ce cet cette
    the and for from with that this your have will file path error failed
    build gradle task project load could not
    """.split()
)


def _brain_root_from_project(project_root: Path | None) -> Path | None:
    """Trouve la racine c8o-ai-brain si le dépôt est voisin du projet."""
    if project_root is None:
        return None
    cur = project_root.resolve()
    for _ in range(12):
        candidate = cur / "c8o-ai-brain"
        if (candidate / "knowledge/memory/LESSONS.md").is_file():
            return candidate
        if cur.parent == cur:
            break
        cur = cur.parent
    return None


def resolve_lessons_path(project_root: Path | None = None) -> Path | None:
    """Résout le chemin de LESSONS.md.

    Priorité : ``CONVERTIGO_LESSONS_PATH`` > ``C8O_AI_BRAIN`` > voisinage du projet
    > répertoire courant.
    """
    env_file = os.environ.get("CONVERTIGO_LESSONS_PATH")
    if env_file:
        p = Path(env_file).expanduser().resolve()
        return p if p.is_file() else None

    env_brain = os.environ.get("C8O_AI_BRAIN")
    if env_brain:
        p = Path(env_brain).expanduser().resolve() / "knowledge/memory/LESSONS.md"
        return p if p.is_file() else None

    if project_root is not None:
        br = _brain_root_from_project(project_root)
        if br is not None:
            p = br / "knowledge/memory/LESSONS.md"
            if p.is_file():
                return p

    cwd = Path.cwd().resolve()
    br = _brain_root_from_project(cwd)
    if br is not None:
        p = br / "knowledge/memory/LESSONS.md"
        if p.is_file():
            return p

    return None


def _tokenize(text: str) -> set[str]:
    words = re.findall(r"[a-zA-Z0-9_àâäéèêëïîôùûçÀÂÄÉÈÊËÏÎÔÙÛÇ]{4,}", text.lower())
    return {w for w in words if w not in _STOP}


def extract_correctif(body: str) -> str:
    """Extrait la ligne **Correctif** d’un bloc leçon."""
    for line in body.splitlines():
        s = line.strip()
        if s.startswith("- **Correctif**"):
            return s.split(":", 1)[-1].strip()
    return ""


def _split_lesson_blocks(text: str) -> list[tuple[str, str]]:
    """Retourne (titre_ligne, corps) pour chaque section ``## ``."""
    parts = re.split(r"\n(?=##\s)", text)
    out: list[tuple[str, str]] = []
    for part in parts:
        p = part.strip()
        if not p.startswith("##"):
            continue
        lines = p.split("\n", 1)
        title = lines[0].strip()
        body = lines[1].strip() if len(lines) > 1 else ""
        out.append((title, body))
    return out


def suggest_lessons_for_error(
    error_text: str,
    lessons_path: Path | None,
    *,
    max_results: int = 5,
    min_score: int = 1,
) -> list[dict[str, Any]]:
    """Retourne les leçons dont le vocabulaire recoupe le message d’erreur."""
    if not lessons_path or not lessons_path.is_file():
        return []
    raw = lessons_path.read_text(encoding="utf-8", errors="replace")
    err_tokens = _tokenize(error_text)
    if not err_tokens:
        return []

    scored: list[tuple[int, str, str]] = []
    for title, body in _split_lesson_blocks(raw):
        blob = f"{title}\n{body}"
        body_tokens = _tokenize(blob)
        score = len(err_tokens & body_tokens)
        if score >= min_score:
            excerpt = body.replace("\n", " ")[:320]
            if len(body) > 320:
                excerpt += "…"
            corr = extract_correctif(body)
            scored.append((score, title, excerpt, corr))

    scored.sort(key=lambda x: -x[0])
    return [
        {"score": s, "title": title, "excerpt": ex, "correctif": corr}
        for s, title, ex, corr in scored[:max_results]
    ]


def brain_memory_status(project_root: Path | None) -> dict[str, Any]:
    """Métadonnées pour ``engine doctor``."""
    p = resolve_lessons_path(project_root)
    if p is None:
        return {
            "memory_lessons_path": "",
            "memory_lessons_available": False,
            "memory_lesson_count": 0,
        }
    text = p.read_text(encoding="utf-8", errors="replace")
    blocks = _split_lesson_blocks(text)
    return {
        "memory_lessons_path": str(p),
        "memory_lessons_available": True,
        "memory_lesson_count": len(blocks),
    }
