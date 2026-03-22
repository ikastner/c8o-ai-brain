#!/usr/bin/env python3
"""Release notes « intelligentes » sans dépendance externe : audit JSON + historique Git."""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def _run_git(args: list[str], cwd: Path) -> str:
    p = subprocess.run(
        ["git", *args],
        cwd=cwd,
        capture_output=True,
        text=True,
        check=False,
    )
    return (p.stdout or "").strip()


def _parse_conventional(subject: str) -> tuple[str, str]:
    s = subject.strip()
    for prefix in (
        "feat",
        "fix",
        "chore",
        "docs",
        "style",
        "refactor",
        "perf",
        "test",
        "build",
        "ci",
    ):
        if s.lower().startswith(f"{prefix}:") or s.lower().startswith(f"{prefix}("):
            return prefix, s
    return "other", s


def _git_log_range(repo: Path, base: str, head: str) -> list[dict[str, str]]:
    fmt = "%H%x1f%s%x1f%b%x1e"
    raw = _run_git(
        ["log", f"{base}..{head}", f"--pretty=format:{fmt}"],
        repo,
    )
    if not raw:
        return []
    entries: list[dict[str, str]] = []
    for block in raw.split("\x1e"):
        block = block.strip()
        if not block:
            continue
        parts = block.split("\x1f")
        if len(parts) < 2:
            continue
        h, subj = parts[0], parts[1]
        body = parts[2] if len(parts) > 2 else ""
        cat, line = _parse_conventional(subj)
        entries.append(
            {
                "hash": h[:7],
                "full_hash": h,
                "category": cat,
                "subject": line,
                "body": body.strip(),
            }
        )
    return entries


def _load_audit(path: Path | None) -> dict[str, Any] | None:
    if not path or not path.is_file():
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None


def _render_markdown(
    *,
    repo: Path,
    base: str,
    head: str,
    audit: dict[str, Any] | None,
    workflow_run: str | None,
    repository: str | None,
) -> str:
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    lines: list[str] = [
        "# Release notes (génération CI — c8o-ai-brain)",
        "",
        f"- **Période Git :** `{base}` → `{head}`",
        f"- **Généré le :** {now}",
        "",
    ]
    if repository:
        lines.append(f"- **Dépôt :** `{repository}`")
    if workflow_run:
        lines.append(f"- **Workflow :** {workflow_run}")
    lines.append("")

    if audit:
        summ = audit.get("summary") or {}
        lines.extend(
            [
                "## Synthèse audit Convertigo",
                "",
                f"| Métrique | Valeur |",
                f"|----------|--------|",
                f"| Fichiers YAML scannés | {audit.get('scanned_files', '—')} |",
                f"| Critiques (SEC001, …) | {summ.get('critical', 0)} |",
                f"| Avertissements (SEC002, …) | {summ.get('warning', 0)} |",
                f"| Statut `ok` | {audit.get('ok', False)} |",
                "",
            ]
        )
        findings = audit.get("findings") or []
        if findings:
            lines.append("### Détail des findings")
            lines.append("")
            for f in findings:
                rid = f.get("rule_id", "?")
                sev = f.get("severity", "?")
                msg = f.get("message", "")
                fil = f.get("file", "")
                hint = f.get("fix_hint", "")
                lines.append(f"- **{rid}** ({sev}) — `{fil}`")
                lines.append(f"  - {msg}")
                if hint:
                    lines.append(f"  - *Piste :* {hint}")
            lines.append("")
        if not audit.get("ok", True):
            lines.extend(
                [
                    "> **Action recommandée :** traiter les findings **critical** avant mise en production ; "
                    "pour SEC001, passer les séquences en `accessibility: Private` et ajouter un contrôle de rôle.",
                    "",
                ]
            )
    else:
        lines.extend(["## Synthèse audit Convertigo", "", "*Aucun fichier `audit.json` fourni — étape ignorée.*", ""])

    commits = _git_log_range(repo, base, head)
    by_cat: dict[str, list[dict[str, str]]] = {}
    for c in commits:
        by_cat.setdefault(c["category"], []).append(c)

    lines.extend(["## Historique des changements (Git)", ""])
    if not commits:
        lines.append("*Aucun commit dans la plage (ou dépôt shallow — augmenter `fetch-depth`).*")
    else:
        order = [
            "feat",
            "fix",
            "perf",
            "refactor",
            "docs",
            "test",
            "build",
            "ci",
            "chore",
            "style",
            "other",
        ]
        for cat in order:
            if cat not in by_cat:
                continue
            title = {
                "feat": "Fonctionnalités",
                "fix": "Corrections",
                "perf": "Performances",
                "refactor": "Refactorings",
                "docs": "Documentation",
                "test": "Tests",
                "build": "Build",
                "ci": "CI/CD",
                "chore": "Maintenance",
                "style": "Style",
                "other": "Autres",
            }.get(cat, cat)
            lines.append(f"### {title}")
            lines.append("")
            for c in by_cat[cat]:
                lines.append(f"- `{c['hash']}` {c['subject']}")
            lines.append("")

    lines.extend(
        [
            "---",
            "",
            "*Notes produites par le script `generate_release_notes.py` (agrégation audit + commits conventionnels).*",
        ]
    )
    return "\n".join(lines) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser(description="Génère des release notes Markdown.")
    ap.add_argument("--repo-root", type=Path, default=Path.cwd(), help="Racine du dépôt Git")
    ap.add_argument("--base", required=True, help="Réf Git de départ (ex. tag ou SHA)")
    ap.add_argument("--head", default="HEAD", help="Réf Git de fin (défaut HEAD)")
    ap.add_argument("--audit-json", type=Path, default=None, help="Sortie JSON de `project audit`")
    ap.add_argument("--output", type=Path, required=True, help="Fichier Markdown de sortie")
    ap.add_argument(
        "--workflow-run-url",
        default=None,
        help="URL du run GitHub Actions",
    )
    args = ap.parse_args()
    workflow_url = args.workflow_run_url
    if not workflow_url and os.environ.get("GITHUB_RUN_ID"):
        gh = os.environ.get("GITHUB_SERVER_URL", "https://github.com").rstrip("/")
        repo = os.environ.get("GITHUB_REPOSITORY", "")
        rid = os.environ.get("GITHUB_RUN_ID", "")
        if repo and rid:
            workflow_url = f"{gh}/{repo}/actions/runs/{rid}"
    repo = args.repo_root.resolve()
    audit = _load_audit(args.audit_json)
    repository = os.environ.get("GITHUB_REPOSITORY")
    md = _render_markdown(
        repo=repo,
        base=args.base,
        head=args.head,
        audit=audit,
        workflow_run=workflow_url,
        repository=repository,
    )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(md, encoding="utf-8")
    print(f"Wrote {args.output}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
