#!/usr/bin/env python3
"""Ajoute une entrée en tête de knowledge/memory/LESSONS.md (après le séparateur ---)."""

from __future__ import annotations

import argparse
import os
import re
import sys
from datetime import date
from pathlib import Path


def _brain_root(explicit: str | None) -> Path:
    if explicit:
        return Path(explicit).expanduser().resolve()
    env = os.environ.get("C8O_AI_BRAIN")
    if env:
        return Path(env).expanduser().resolve()
    # scripts/ -> parent = racine c8o-ai-brain
    return Path(__file__).resolve().parent.parent


def _format_entry(
    *,
    title: str,
    context: str,
    symptom: str,
    cause: str,
    solution: str,
    prevention: str,
    snippet: str,
    links: str,
    day: str,
) -> str:
    lines = [
        f"## {day} — {title.strip()}",
        "",
        f"- **Contexte** : {context.strip()}",
        f"- **Symptôme** : {symptom.strip()}",
        f"- **Cause racine** : {cause.strip()}",
        f"- **Correctif** : {solution.strip()}",
        f"- **Prévention** : {prevention.strip()}",
        f"- **Liens** : {links.strip()}",
    ]
    if snippet.strip():
        lines.extend(
            [
                "- **Snippet** :",
                "",
                "```",
                snippet.rstrip(),
                "```",
            ]
        )
    lines.append("")
    return "\n".join(lines)


def _insert_after_separator(content: str, block: str) -> str:
    """Insère le bloc juste après la première ligne `---` du fichier."""
    sep = "---"
    idx = content.find(sep)
    if idx == -1:
        return block.rstrip() + "\n\n" + content

    after_sep = idx + len(sep)
    # Sauter le saut de ligne suivant le ---
    while after_sep < len(content) and content[after_sep] in "\r\n":
        after_sep += 1

    head = content[:after_sep]
    tail = content[after_sep:]

    # Retirer le placeholder « aucune leçon » une fois qu’on ajoute du contenu réel
    tail = re.sub(
        r"^\s*_\([^)]*\)_\s*\n?",
        "",
        tail,
        count=1,
        flags=re.MULTILINE,
    )

    return head + block + tail


def main() -> int:
    ap = argparse.ArgumentParser(description="Capitalisation vers LESSONS.md")
    ap.add_argument("--title", required=True, help="Titre court de la leçon")
    ap.add_argument("--context", required=True, help="Contexte (moteur, projet, template…)")
    ap.add_argument("--solution", required=True, help="Correctif / solution appliquée")
    ap.add_argument("--snippet", default="", help="Extrait de code (optionnel)")
    ap.add_argument("--symptom", default="—", help="Ce qui était visible (Gradle, UI…)")
    ap.add_argument("--cause", default="—", help="Cause racine")
    ap.add_argument("--prevention", default="—", help="Règle pour la prochaine fois")
    ap.add_argument("--links", default="—", help="Issue, PR, lien interne…")
    ap.add_argument("--date", default="", help="YYYY-MM-DD (défaut : aujourd’hui)")
    ap.add_argument("--brain-root", default=None, help="Racine c8o-ai-brain (sinon C8O_AI_BRAIN ou auto)")
    ap.add_argument(
        "--dry-run",
        action="store_true",
        help="Affiche le bloc sans écrire le fichier",
    )
    args = ap.parse_args()

    root = _brain_root(args.brain_root)
    lessons = root / "knowledge/memory/LESSONS.md"
    if not lessons.is_file():
        print(f"Fichier introuvable: {lessons}", file=sys.stderr)
        return 1

    day = args.date.strip() or date.today().isoformat()
    block = _format_entry(
        title=args.title,
        context=args.context,
        symptom=args.symptom,
        cause=args.cause,
        solution=args.solution,
        prevention=args.prevention,
        snippet=args.snippet,
        links=args.links,
        day=day,
    )

    if args.dry_run:
        print(block)
        return 0

    text = lessons.read_text(encoding="utf-8")
    new_text = _insert_after_separator(text, block)
    lessons.write_text(new_text, encoding="utf-8")
    print(f"OK — entrée ajoutée dans {lessons}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
