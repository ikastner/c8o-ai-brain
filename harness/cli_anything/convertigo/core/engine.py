"""Run Gradle (Convertigo plugin / moteur) against a project directory."""

from __future__ import annotations

import os
import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Sequence

# Tâches documentées (com.convertigo.gradle.ConvertigoPlugin)
DEFAULT_TASKS: tuple[str, ...] = (
    "load",
    "export",
    "generateMobileBuilder",
    "compileMobileBuilder",
    "car",
    "deploy",
    "remoteBuild",
    "launchRemoteBuild",
    "downloadRemoteBuild",
    "localBuild",
    "exportDependencies",
)


@dataclass
class GradleEnv:
    """How to invoke Gradle for a Convertigo project."""

    gradle_cmd: list[str]
    source: str  # "gradlew" | "gradle" | "CONVERTIGO_GRADLEW"


def find_gradle_command(project_root: Path) -> GradleEnv:
    """Préfère ``CONVERTIGO_GRADLEW`` (ex. gradlew du repo moteur) avec ``-p <projet>``."""
    root = project_root.resolve()
    override = os.environ.get("CONVERTIGO_GRADLEW")
    if override:
        p = Path(override).expanduser().resolve()
        if p.is_file() and os.access(p, os.X_OK):
            return GradleEnv(
                gradle_cmd=[str(p), "-p", str(root)],
                source="CONVERTIGO_GRADLEW",
            )
    gw = root / "gradlew"
    if gw.is_file() and os.access(gw, os.X_OK):
        return GradleEnv(gradle_cmd=[str(gw)], source="gradlew")
    gwin = shutil.which("gradle")
    if gwin:
        return GradleEnv(gradle_cmd=[gwin], source="gradle")
    raise FileNotFoundError(
        "Aucun gradlew dans le projet, pas de CONVERTIGO_GRADLEW, et aucun «gradle» dans le PATH."
    )


def run_gradle(
    project_root: Path,
    args: Sequence[str],
    *,
    env: dict[str, str] | None = None,
    cwd: Path | None = None,
) -> subprocess.CompletedProcess[str]:
    """Run Gradle with ``args`` (e.g. ``['load']`` ou ``['tasks', '--all']``)."""
    ge = find_gradle_command(project_root)
    cmd = [*ge.gradle_cmd, *args]
    base_env = os.environ.copy()
    if env:
        base_env.update(env)
    if cwd is not None:
        run_cwd = cwd
    elif ge.source == "CONVERTIGO_GRADLEW":
        # Le script gradlew doit s'exécuter depuis son dépôt (wrapper).
        run_cwd = Path(ge.gradle_cmd[0]).resolve().parent
    else:
        run_cwd = project_root.resolve()
    return subprocess.run(
        cmd,
        cwd=run_cwd,
        env=base_env,
        capture_output=True,
        text=True,
        check=False,
    )


def doctor(project_root: Path) -> dict[str, object]:
    """Diagnostics for agents (JSON-serializable)."""
    root = project_root.resolve()
    gw_override = os.environ.get("CONVERTIGO_GRADLEW", "")
    out: dict[str, object] = {
        "project_root": str(root),
        "c8oProject_yaml": (root / "c8oProject.yaml").is_file(),
        "gradlew": (root / "gradlew").is_file(),
        "gradle_in_path": shutil.which("gradle") or "",
        "CONVERTIGO_GRADLEW": gw_override,
        "CONVERTIGO_PROJECT_SEARCH_ROOT": os.environ.get("CONVERTIGO_PROJECT_SEARCH_ROOT", ""),
        "CONVERTIGO_PROJECT": os.environ.get("CONVERTIGO_PROJECT", ""),
    }
    try:
        ge = find_gradle_command(root)
        out["gradle_resolution"] = ge.source
        out["gradle_cmd0"] = ge.gradle_cmd[0]
    except FileNotFoundError as e:
        out["gradle_resolution"] = None
        out["gradle_error"] = str(e)
    return out
