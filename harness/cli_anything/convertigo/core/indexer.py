"""Index de dépendances entre objets Convertigo (YAML _c8oProject + sources mobiles)."""

from __future__ import annotations

import re
from collections import defaultdict
from pathlib import Path
from typing import Any, Iterator

# Références YAML / TS / HTML (heuristiques — étendre selon les projets)
_RE_SEQUENCE_NAME = re.compile(
    r"^\s*sequenceName\s*:\s*(.+?)\s*$",
    re.MULTILINE | re.IGNORECASE,
)
_RE_CONNECTOR_NAME = re.compile(
    r"^\s*connectorName\s*:\s*(.+?)\s*$",
    re.MULTILINE | re.IGNORECASE,
)
_RE_TARGET_SEQUENCE = re.compile(
    r"^\s*targetSequence\s*:\s*(.+?)\s*$",
    re.MULTILINE | re.IGNORECASE,
)
_RE_SEQUENCE_FIELD = re.compile(
    r"^\s*sequence\s*:\s*(.+?)\s*$",
    re.MULTILINE | re.IGNORECASE,
)
_RE_SHEET_REF = re.compile(r"🗏\s*([^\s#]+)")
_RE_BEAN_KEY = re.compile(r"^\s*↓([^\s\[]+)\s*\[", re.MULTILINE)
_RE_TS_CALL = re.compile(
    r"\.call\s*\(\s*(['\"])([^'\"]+)\1\s*\)",
    re.MULTILINE,
)
_RE_TS_CALL_ALT = re.compile(
    r"CallSequenceAction[^;{]*sequenceName\s*:\s*(['\"])([^'\"]+)\1",
    re.MULTILINE | re.IGNORECASE,
)


def _strip_yaml_value(raw: str) -> str:
    s = raw.strip()
    if (s.startswith('"') and s.endswith('"')) or (s.startswith("'") and s.endswith("'")):
        return s[1:-1]
    if s.startswith("="):
        s = s[1:].strip()
    return s.strip()


def _iter_mobile_roots(project_root: Path) -> list[Path]:
    roots: list[Path] = []
    for rel in (
        "DisplayObjects/mobile",
        "_private/ionic",
        "DisplayObjects",
    ):
        p = project_root / rel
        if p.is_dir():
            roots.append(p)
    return roots


def _iter_scan_files(project_root: Path) -> Iterator[tuple[Path, str]]:
    """Chemins relatifs POSIX + type: yaml | ts | html | c8o."""
    root = project_root.resolve()
    c8o = root / "c8oProject.yaml"
    if c8o.is_file():
        yield c8o, "c8o"

    base = root / "_c8oProject"
    if base.is_dir():
        for p in sorted(base.rglob("*.yaml")):
            yield p, "yaml"
        for p in sorted(base.rglob("*.yml")):
            yield p, "yaml"

    for mroot in _iter_mobile_roots(project_root):
        for ext, kind in ((".ts", "ts"), (".html", "html")):
            for p in sorted(mroot.rglob(f"*{ext}")):
                if p.is_file():
                    yield p, kind


def _extract_symbols_from_text(
    text: str,
    path: str,
    fkind: str,
) -> list[tuple[str, str]]:
    """Retourne (symbole, type_ref)."""
    found: list[tuple[str, str]] = []

    def add(sym: str, ref: str) -> None:
        sym = sym.strip()
        if not sym or sym.startswith("="):
            return
        sym = _strip_yaml_value(sym)
        if sym and not sym.startswith("/*"):
            found.append((sym, ref))

    for m in _RE_SEQUENCE_NAME.finditer(text):
        add(m.group(1), "sequenceName")
    for m in _RE_CONNECTOR_NAME.finditer(text):
        add(m.group(1), "connectorName")
    for m in _RE_TARGET_SEQUENCE.finditer(text):
        add(m.group(1), "targetSequence")
    if fkind == "yaml" and (
        ".test.yaml" in path or ".test.yml" in path or "/tests/" in path.replace("\\", "/")
    ):
        for m in _RE_SEQUENCE_FIELD.finditer(text):
            add(m.group(1), "test.sequence")

    for m in _RE_SHEET_REF.finditer(text):
        refp = m.group(1).strip()
        # séquence : sequences/foo.yaml -> foo
        if "sequences/" in refp and refp.endswith((".yaml", ".yml")):
            stem = Path(refp).stem
            if stem:
                found.append((stem, "sheet.sequences"))
        else:
            found.append((Path(refp).stem, "sheet"))

    for m in _RE_BEAN_KEY.finditer(text):
        found.append((m.group(1).strip(), "bean_key"))

    if fkind in ("ts", "html"):
        for m in _RE_TS_CALL.finditer(text):
            found.append((m.group(2).strip(), "ts.call"))
        for m in _RE_TS_CALL_ALT.finditer(text):
            found.append((m.group(2).strip(), "ts.sequenceName"))

    return found


def build_index(project_root: Path) -> dict[str, Any]:
    """Construit un index symbol -> occurrences (fichier + type de ref)."""
    root = project_root.resolve()
    by_symbol: dict[str, list[dict[str, str]]] = defaultdict(list)

    for path, fkind in _iter_scan_files(root):
        rel = path.relative_to(root).as_posix()
        fk = "yaml" if fkind == "c8o" else fkind
        try:
            text = path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        for sym, ref in _extract_symbols_from_text(text, rel, fk):
            by_symbol[sym].append({"file": rel, "ref_kind": ref})

    return {
        "project_root": str(root),
        "symbols": {k: v for k, v in sorted(by_symbol.items(), key=lambda x: x[0].lower())},
        "symbol_count": len(by_symbol),
    }


def impact(project_root: Path, symbol: str) -> dict[str, Any]:
    """Liste les fichiers qui référencent ``symbol`` (d’après l’index)."""
    idx = build_index(project_root)
    hits = idx["symbols"].get(symbol, [])
    files = sorted({h["file"] for h in hits})
    return {
        "symbol": symbol,
        "referenced_by": files,
        "occurrences": hits,
        "file_count": len(files),
    }


def _replace_symbol_in_text(
    text: str, old: str, new: str, *, rel_path: str = ""
) -> tuple[str, int]:
    """Remplacements ciblés ; retourne (nouveau_texte, nombre_de_substitutions)."""
    if old == new:
        return text, 0
    total = 0
    out = text
    esc = re.escape(old)
    rp = rel_path.replace("\\", "/")

    def subn(pattern: str, repl: Any) -> None:
        nonlocal out, total
        new_out, n = re.subn(pattern, repl, out, flags=re.MULTILINE | re.IGNORECASE)
        out = new_out
        total += n

    def line_val(m: re.Match[str]) -> str:
        return m.group(1) + m.group(2) + new + m.group(4)

    # sequenceName / connectorName / targetSequence
    subn(rf"^(\s*sequenceName\s*:\s*)(['\"]?)({esc})(['\"]?\s*)$", line_val)
    subn(rf"^(\s*connectorName\s*:\s*)(['\"]?)({esc})(['\"]?\s*)$", line_val)
    subn(rf"^(\s*targetSequence\s*:\s*)(['\"]?)({esc})(['\"]?\s*)$", line_val)
    if ".test.yaml" in rp or ".test.yml" in rp or "/tests/" in rp:
        subn(rf"^(\s*sequence\s*:\s*)(['\"]?)({esc})(['\"]?\s*)$", line_val)

    def bean_key(m: re.Match[str]) -> str:
        return m.group(1) + new + m.group(3)

    subn(rf"^(\s*↓)({esc})(\s*\[)", bean_key)

    def ts_call(m: re.Match[str]) -> str:
        return m.group(1) + m.group(2) + new + m.group(4)

    subn(rf"(\.call\s*\(\s*)(['\"])({esc})(['\"])", ts_call)

    def seq_inline(m: re.Match[str]) -> str:
        return m.group(1) + m.group(2) + new + m.group(4)

    subn(rf"(sequenceName\s*:\s*)(['\"])({esc})(['\"])", seq_inline)

    def sheet_ref(m: re.Match[str]) -> str:
        return m.group(1) + new + m.group(3)

    subn(rf"(🗏\s*sequences/)({esc})(\.ya?ml)", sheet_ref)

    return out, total


def _rename_sequence_file_if_exists(
    project_root: Path, old: str, new: str
) -> tuple[str | None, bool]:
    """Renomme ``_c8oProject/sequences/{old}.yaml`` si présent."""
    root = project_root.resolve()
    for ext in (".yaml", ".yml"):
        p = root / "_c8oProject" / "sequences" / f"{old}{ext}"
        if p.is_file():
            dest = p.with_name(f"{new}{ext}")
            if dest.exists():
                raise OSError(f"Cible existe déjà: {dest}")
            p.rename(dest)
            return dest.relative_to(root).as_posix(), True
    return None, False


def rename_symbol(
    project_root: Path,
    old: str,
    new: str,
    *,
    dry_run: bool = False,
    rename_file: bool = True,
) -> dict[str, Any]:
    """
    Remplace ``old`` par ``new`` dans les fichiers indexés (YAML + TS + HTML + c8oProject.yaml).
    Si ``rename_file``, renomme ``_c8oProject/sequences/{old}.yaml`` lorsqu’il existe.
    """
    if not old or not new:
        raise ValueError("old et new doivent être non vides")
    if old == new:
        raise ValueError("old et new identiques")

    root = project_root.resolve()
    idx = build_index(root)
    files_to_touch: set[str] = set()
    if old in idx["symbols"]:
        for h in idx["symbols"][old]:
            files_to_touch.add(h["file"])
    # Toujours parcourir tous les fichiers scannés pour les refs non indexées (ex: commentaires)
    all_rels = {p.relative_to(root).as_posix() for p, _ in _iter_scan_files(root)}

    # Inclure tout fichier pouvant contenir old comme identifiant
    for rel in all_rels:
        try:
            t = (root / rel).read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        if old in t and (
            re.search(rf"\b{re.escape(old)}\b", t)
            or f"↓{old}" in t
            or f"sequences/{old}." in t
        ):
            files_to_touch.add(rel)

    stats: list[dict[str, Any]] = []
    total_subs = 0

    for rel in sorted(files_to_touch):
        path = root / rel
        text = path.read_text(encoding="utf-8", errors="replace")
        new_text, n = _replace_symbol_in_text(text, old, new, rel_path=rel)
        if n > 0:
            total_subs += n
            if not dry_run:
                path.write_text(new_text, encoding="utf-8")
            stats.append({"file": rel, "replacements": n})

    file_renamed: str | None = None
    if rename_file and not dry_run:
        rel, did = _rename_sequence_file_if_exists(root, old, new)
        if did:
            file_renamed = rel
    elif rename_file and dry_run:
        for ext in (".yaml", ".yml"):
            p = root / "_c8oProject" / "sequences" / f"{old}{ext}"
            if p.is_file():
                file_renamed = p.relative_to(root).as_posix() + f" -> .../{new}{ext}"
                break

    return {
        "old": old,
        "new": new,
        "dry_run": dry_run,
        "files_modified": [s["file"] for s in stats],
        "details": stats,
        "total_replacements": total_subs,
        "sequence_file_renamed": file_renamed,
    }


def run_tests_after_rename(project_root: Path, *, execute: bool = False) -> dict[str, Any]:
    """Lance ``project test`` (Sequence-Test-Runner)."""
    from cli_anything.convertigo.core import tester as tester_mod

    return tester_mod.run_project_tests(project_root, execute=execute, base_url=None)
