"""Audit sécurité / qualité sur les YAML Convertigo (_c8oProject)."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

# Séquence « publique » avec requêtes SQL destructrices
RULE_PUBLIC_SQL_MUTATION = "SEC001"
# HttpConnector avec URI statique (sans formule =)
RULE_HTTP_STATIC_URI = "SEC002"

_RE_PUBLIC = re.compile(r"(?im)^\s*accessibility\s*:\s*Public\s*$")
_RE_DANGEROUS_SQL = re.compile(
    r"\b(UPDATE|DELETE)\b",
    re.IGNORECASE,
)
# httpUri: https://... sans formule Convertigo (= en tête de valeur)
_RE_HTTP_URI_STATIC = re.compile(
    r"^\s*httpUri\s*:\s*https?://",
    re.IGNORECASE | re.MULTILINE,
)
_RE_HTTP_CONNECTOR = re.compile(r"connectors\.HttpConnector|HttpConnector", re.IGNORECASE)


def _scan_file_text(relative: str, text: str) -> list[dict[str, Any]]:
    findings: list[dict[str, Any]] = []
    is_sequence = "sequences" in relative.replace("\\", "/") and relative.endswith(
        (".yaml", ".yml")
    )

    if is_sequence and _RE_PUBLIC.search(text) and _RE_DANGEROUS_SQL.search(text):
        if _sql_mutation_in_sql_context(text):
            findings.append(
                {
                    "rule_id": RULE_PUBLIC_SQL_MUTATION,
                    "severity": "critical",
                    "file": relative,
                    "message": "Séquence Public avec SQL UPDATE ou DELETE — risque d'exposition non contrôlée.",
                    "auto_fixable": True,
                    "fix_hint": "Passer en accessibility: Private et ajouter un contrôle de rôle (step dédié).",
                }
            )

    if _RE_HTTP_CONNECTOR.search(text) and "httpuri" in text.lower():
        if _RE_HTTP_URI_STATIC.search(text):
            findings.append(
                {
                    "rule_id": RULE_HTTP_STATIC_URI,
                    "severity": "warning",
                    "file": relative,
                    "message": "HttpConnector avec httpUri statique (https://...) — préférer une formule (=variable ou =concaténation).",
                    "auto_fixable": False,
                    "fix_hint": "Utiliser httpUri: =... avec des variables de projet.",
                }
            )

    return findings


def _sql_mutation_in_sql_context(text: str) -> bool:
    """Heuristique : UPDATE/DELETE pertinents (connecteur SQL / requête)."""
    if not _RE_DANGEROUS_SQL.search(text):
        return False
    low = text.lower()
    return (
        "sql" in low
        or "query" in low
        or "sqlconnector" in low
        or "jdbc" in low
        or "transactionstep" in low
    )


def audit_project(project_root: Path) -> dict[str, Any]:
    """Parcourt les YAML sous ``_c8oProject`` et retourne un rapport structuré."""
    root = project_root.resolve()
    base = root / "_c8oProject"
    if not base.is_dir():
        return {
            "ok": True,
            "scanned_files": 0,
            "summary": {"critical": 0, "warning": 0},
            "findings": [],
            "has_critical": False,
            "note": "_c8oProject absent — rien à auditer.",
        }

    findings: list[dict[str, Any]] = []
    scanned = 0
    for path in sorted(base.rglob("*")):
        if not path.is_file() or path.suffix.lower() not in (".yaml", ".yml"):
            continue
        scanned += 1
        rel = path.relative_to(root).as_posix()
        try:
            text = path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        findings.extend(_scan_file_text(rel, text))

    critical = sum(1 for f in findings if f.get("severity") == "critical")
    warning = sum(1 for f in findings if f.get("severity") == "warning")

    return {
        "ok": critical == 0,
        "scanned_files": scanned,
        "summary": {"critical": critical, "warning": warning},
        "findings": findings,
        "has_critical": critical > 0,
    }
