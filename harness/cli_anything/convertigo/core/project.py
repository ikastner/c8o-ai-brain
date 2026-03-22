"""Parse and inspect Convertigo project metadata (c8oProject.yaml)."""

from __future__ import annotations

import os
import re
from pathlib import Path
from typing import Any

import yaml

# Top-level key in c8oProject.yaml (arrow notation)
_CONVERTIGO_ENGINE = re.compile(r"^↑convertigo:\s*(.+)$", re.MULTILINE)


def find_project_root(start: Path | None = None) -> Path:
    """Walk up from ``start`` (or cwd) until ``c8oProject.yaml`` is found.

    Si ``CONVERTIGO_PROJECT_SEARCH_ROOT`` est défini, la recherche commence
    depuis ce répertoire (chemins relatifs au workspace) au lieu du cwd.
    """
    env_root = os.environ.get("CONVERTIGO_PROJECT_SEARCH_ROOT")
    if env_root:
        start = Path(env_root).expanduser().resolve()
    cur = (start or Path.cwd()).resolve()
    max_depth = int(os.environ.get("CONVERTIGO_PROJECT_SEARCH_MAX_DEPTH", "64"))
    for _ in range(max_depth):
        candidate = cur / "c8oProject.yaml"
        if candidate.is_file():
            return cur
        if cur.parent == cur:
            break
        cur = cur.parent
    raise FileNotFoundError(
        "Aucun c8oProject.yaml trouvé (remontée depuis le répertoire courant "
        "ou CONVERTIGO_PROJECT_SEARCH_ROOT)."
    )


def load_yaml(path: Path) -> Any:
    with path.open("r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def parse_engine_version(yaml_text: str) -> str | None:
    m = _CONVERTIGO_ENGINE.search(yaml_text)
    return m.group(1).strip() if m else None


def project_name_from_yaml(data: Any) -> str | None:
    """Best-effort project name from parsed YAML structure."""
    if not isinstance(data, dict):
        return None
    for k, v in data.items():
        if isinstance(k, str) and "↓" in k and "[" in k:
            # e.g. '↓nom_du_projet [core.Project]:'
            inner = k.split("↓", 1)[-1].strip()
            name = inner.split("[", 1)[0].strip()
            if name:
                return name
    return None


def collect_yaml_files(root: Path, subdir: str = "_c8oProject") -> list[str]:
    """Relative POSIX paths of ``*.yaml`` / ``*.yml`` under ``root / subdir``."""
    base = root / subdir
    if not base.is_dir():
        return []
    out: list[str] = []
    for p in sorted(base.rglob("*.yaml")):
        out.append(p.relative_to(root).as_posix())
    for p in sorted(base.rglob("*.yml")):
        rel = p.relative_to(root).as_posix()
        if rel not in out:
            out.append(rel)
    return out


def info_dict(root: Path) -> dict[str, Any]:
    """Structured summary for ``project info`` / JSON output."""
    c8o = root / "c8oProject.yaml"
    if not c8o.is_file():
        raise FileNotFoundError(f"Projet invalide: {c8o} introuvable.")
    text = c8o.read_text(encoding="utf-8")
    data = load_yaml(c8o)
    return {
        "project_root": str(root),
        "c8oProject_yaml": str(c8o),
        "engine_version_declared": parse_engine_version(text),
        "project_name": project_name_from_yaml(data),
        "yaml_keys_sample": list(data.keys())[:12] if isinstance(data, dict) else [],
        "c8o_yaml_files": collect_yaml_files(root),
        "has_private_ionic": (root / "_private" / "ionic").is_dir(),
        "has_display_objects_mobile": (root / "DisplayObjects" / "mobile").is_dir(),
    }
