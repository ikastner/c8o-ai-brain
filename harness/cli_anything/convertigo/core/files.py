"""Safe file operations confined to a Convertigo project root."""

from __future__ import annotations

import os
from pathlib import Path


def resolve_under_root(root: Path, relative: str) -> Path:
    """Resolve ``relative`` under ``root``; reject path traversal."""
    root = root.resolve()
    rel = relative.strip().replace("\\", "/").lstrip("/")
    target = (root / rel).resolve()
    try:
        target.relative_to(root)
    except ValueError as e:
        raise ValueError(f"Chemin hors du projet: {relative}") from e
    return target


def read_text(root: Path, relative: str, max_bytes: int = 2_000_000) -> str:
    path = resolve_under_root(root, relative)
    if not path.is_file():
        raise FileNotFoundError(str(path))
    size = path.stat().st_size
    if size > max_bytes:
        raise ValueError(f"Fichier trop volumineux ({size} octets > {max_bytes}).")
    return path.read_text(encoding="utf-8", errors="replace")


def write_text(root: Path, relative: str, content: str, max_bytes: int = 2_000_000) -> None:
    if len(content.encode("utf-8")) > max_bytes:
        raise ValueError(f"Contenu trop volumineux (max {max_bytes} octets).")
    path = resolve_under_root(root, relative)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def list_dir(
    root: Path,
    relative: str = "",
    *,
    pattern: str | None = None,
) -> list[str]:
    """List files and directories one level deep (relative paths)."""
    base = resolve_under_root(root, relative or ".")
    if not base.is_dir():
        raise NotADirectoryError(str(base))
    names: list[str] = []
    for entry in sorted(base.iterdir(), key=lambda p: (not p.is_dir(), p.name.lower())):
        rel = entry.relative_to(root).as_posix()
        if pattern and pattern not in entry.name:
            continue
        names.append(rel + ("/" if entry.is_dir() else ""))
    return names
