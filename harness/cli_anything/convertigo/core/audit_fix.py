"""Correctifs automatiques issus de l'audit (ex. accessibility: Private)."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

_RE_ACCESS_PUBLIC = re.compile(
    r"(?m)^(\s*accessibility\s*:\s*)Public\s*$",
    re.IGNORECASE,
)


def collect_audit_private_fixes(audit_result: dict[str, Any]) -> list[dict[str, Any]]:
    """Liste les fichiers SEC001 auto-fixables."""
    out: list[dict[str, Any]] = []
    for f in audit_result.get("findings") or []:
        if f.get("rule_id") != "SEC001" or not f.get("auto_fixable"):
            continue
        out.append({"file": f["file"], "rule_id": f["rule_id"], "message": f.get("message", "")})
    return out


def apply_accessibility_private(project_root: Path, relative_path: str) -> dict[str, Any]:
    """Remplace ``accessibility: Public`` par ``accessibility: Private`` (1ère occurrence)."""
    root = project_root.resolve()
    target = root / relative_path
    try:
        target.relative_to(root)
    except ValueError:
        return {"ok": False, "error": "path_traversal"}
    if not target.is_file():
        return {"ok": False, "error": "file_not_found"}
    text = target.read_text(encoding="utf-8", errors="replace")
    new_text, n = _RE_ACCESS_PUBLIC.subn(r"\1Private", text, count=1)
    if n == 0:
        return {"ok": False, "error": "no_public_accessibility_found"}
    target.write_text(new_text, encoding="utf-8")
    return {"ok": True, "file": relative_path, "replacements": n}


def offer_audit_private_fixes(
    audit_result: dict[str, Any],
    project_root: Path,
    *,
    auto_yes: bool,
    json_mode: bool,
) -> dict[str, Any]:
    """Propose / applique Private sur chaque finding SEC001."""
    result: dict[str, Any] = {
        "audit_fix_status": "none",
        "audit_fix_results": [],
    }
    fixes = collect_audit_private_fixes(audit_result)
    if not fixes:
        result["audit_fix_status"] = "no_sec001_fixable"
        return result

    result["audit_fix_proposed"] = fixes

    if json_mode:
        result["audit_fix_status"] = "proposed"
        return result

    for item in fixes:
        rel = item["file"]
        if not auto_yes:
            try:
                import click

                if not click.confirm(
                    f"\n[--fix] Passer la séquence en Private ?\n  {rel}",
                    default=False,
                ):
                    result["audit_fix_results"].append({"file": rel, "skipped": True})
                    continue
            except Exception:
                result["audit_fix_status"] = "needs_interactive_terminal"
                return result
        out = apply_accessibility_private(project_root, rel)
        result["audit_fix_results"].append(out)

    acted = [r for r in result["audit_fix_results"] if not r.get("skipped")]
    if not acted and result["audit_fix_results"]:
        result["audit_fix_status"] = "all_skipped"
    elif acted and all(r.get("ok") for r in acted):
        result["audit_fix_status"] = "applied"
    elif acted:
        result["audit_fix_status"] = "partial"
    return result
