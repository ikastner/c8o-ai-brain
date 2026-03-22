"""Propositions de correctifs scriptables à partir du champ **Correctif** dans LESSONS.md."""

from __future__ import annotations

import os
import re
import shlex
import subprocess
from pathlib import Path
from typing import Any


def parse_gradle_command_from_correctif(correctif: str) -> list[str] | None:
    """Extrait ``./gradlew …`` ou ``gradlew …`` documenté dans le correctif."""
    if not correctif or "gradlew" not in correctif.lower():
        return None
    tick = re.search(r"`([^`]*gradlew[^`]*)`", correctif, re.IGNORECASE)
    if tick:
        try:
            return shlex.split(tick.group(1).strip())
        except ValueError:
            return None
    for line in correctif.splitlines():
        line = line.strip()
        if line.startswith("./gradlew") or (line.startswith("gradlew") and " " in line):
            try:
                return shlex.split(line)
            except ValueError:
                return None
    m = re.search(
        r"(\./gradlew\s+[^\n]+|gradlew\s+[^\n]+)",
        correctif,
        re.IGNORECASE,
    )
    if m:
        try:
            return shlex.split(m.group(1).strip())
        except ValueError:
            return None
    return None


def resolve_fix_cwd(project_root: Path, argv: list[str]) -> Path | None:
    """Répertoire où se trouve ``gradlew`` pour exécuter le correctif."""
    eng = os.environ.get("CONVERTIGO_ENGINE_ROOT")
    if eng:
        p = Path(eng).expanduser().resolve()
        if (p / "gradlew").is_file():
            return p
    gw = os.environ.get("CONVERTIGO_GRADLEW")
    if gw:
        p = Path(gw).expanduser().resolve().parent
        if (p / "gradlew").is_file():
            return p
    # projet lui-même (rare pour publishToMavenLocal)
    if (project_root / "gradlew").is_file():
        return project_root.resolve()
    return None


def normalize_gradle_argv(cwd: Path, argv: list[str]) -> list[str] | None:
    """``[str(gradlew)] + tâches`` à partir d’argv parsé (``./gradlew`` ou ``gradlew``)."""
    gw = cwd / "gradlew"
    if not gw.is_file():
        return None
    if not argv:
        return None
    first = argv[0].replace("\\", "/")
    if first.endswith("gradlew"):
        return [str(gw.resolve())] + argv[1:]
    return None


def collect_fix_proposals(
    suggestions: list[dict[str, Any]],
    project_root: Path,
) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    for s in suggestions:
        corr = (s.get("correctif") or "").strip()
        if not corr:
            continue
        argv = parse_gradle_command_from_correctif(corr)
        if not argv:
            continue
        cwd = resolve_fix_cwd(project_root, argv)
        if cwd is None:
            out.append(
                {
                    "title": s.get("title", ""),
                    "correctif": corr,
                    "argv": argv,
                    "cwd": "",
                    "ready": False,
                    "hint": "Définir CONVERTIGO_ENGINE_ROOT (clone moteur Convertigo) ou un CONVERTIGO_GRADLEW valide.",
                }
            )
            continue
        cmd = normalize_gradle_argv(cwd, argv)
        if not cmd:
            continue
        out.append(
            {
                "title": s.get("title", ""),
                "correctif": corr,
                "argv": argv,
                "command": cmd,
                "cwd": str(cwd),
                "ready": True,
            }
        )
    return out


def offer_and_maybe_run_fix(
    proposals: list[dict[str, Any]],
    *,
    project_root: Path,
    auto_yes: bool,
    json_mode: bool,
) -> dict[str, Any]:
    """Propose (et éventuellement exécute) le premier correctif prêt."""
    result: dict[str, Any] = {
        "fix_status": "none",
        "fix_executed": False,
        "fix_output": "",
    }
    ready = [p for p in proposals if p.get("ready")]
    if not proposals:
        result["fix_status"] = "no_proposals"
        return result
    if not ready:
        result["fix_status"] = "no_scriptable_or_missing_cwd"
        result["fix_proposals"] = proposals
        return result

    p0 = ready[0]
    cwd = Path(p0["cwd"])
    cmd = p0["command"]
    result["fix_proposed"] = {"cwd": str(cwd), "command": cmd}

    if json_mode:
        result["fix_status"] = "proposed"
        return result

    if not auto_yes:
        try:
            import click

            q = (
                f"\n[--fix] Exécuter le correctif issu de la mémoire ?\n"
                f"  cd {cwd}\n  {' '.join(shlex.quote(x) for x in cmd)}"
            )
            if not click.confirm(q, default=False):
                result["fix_status"] = "declined"
                return result
        except Exception:
            result["fix_status"] = "needs_interactive_terminal"
            return result

    cp = subprocess.run(
        cmd,
        cwd=cwd,
        capture_output=True,
        text=True,
        check=False,
    )
    result["fix_executed"] = True
    result["fix_returncode"] = cp.returncode
    result["fix_output"] = (cp.stdout or "") + (cp.stderr or "")
    result["fix_status"] = "executed_ok" if cp.returncode == 0 else "executed_failed"
    return result
