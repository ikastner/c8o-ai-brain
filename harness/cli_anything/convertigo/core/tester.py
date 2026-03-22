"""Sequence-Test-Runner — tests fonctionnels décrits en *.test.yaml sous _c8oProject/tests/."""

from __future__ import annotations

import ast
import json
import os
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urlencode
from urllib.request import Request, urlopen

import yaml

from cli_anything.convertigo.core import project as project_mod

DEFAULT_BASE_URL = os.environ.get(
    "CONVERTIGO_TEST_BASE_URL", "http://127.0.0.1:18080/convertigo"
)
URL_PATTERN = os.environ.get(
    "CONVERTIGO_TEST_URL_PATTERN",
    "{base}/projects/{project}/sequences/{sequence}",
)


@dataclass
class TestResult:
    name: str
    file: str
    status: str  # PASSED | FAILED | SKIPPED
    message: str = ""
    diff: list[str] = field(default_factory=list)
    http_status: int | None = None
    execution_mode: str = ""  # http | mock | validate_only


def _load_yaml(path: Path) -> dict[str, Any]:
    with path.open(encoding="utf-8") as f:
        data = yaml.safe_load(f)
    if not isinstance(data, dict):
        raise ValueError(f"Fichier test invalide (racine dict attendue): {path}")
    return data


def _validate_spec(spec: dict[str, Any], path: Path) -> None:
    for key in ("sequence", "input", "expected"):
        if key not in spec:
            raise ValueError(f"{path}: champ obligatoire manquant: {key}")
    if not isinstance(spec["input"], dict):
        raise ValueError(f"{path}: 'input' doit être un dictionnaire")
    if not isinstance(spec["expected"], dict):
        raise ValueError(f"{path}: 'expected' doit être un dictionnaire")


def find_test_files(project_root: Path) -> list[Path]:
    base = project_root.resolve() / "_c8oProject" / "tests"
    if not base.is_dir():
        return []
    out: list[Path] = []
    for p in sorted(base.rglob("*.test.yaml")):
        if p.is_file():
            out.append(p)
    for p in sorted(base.rglob("*.test.yml")):
        if p.is_file() and p not in out:
            out.append(p)
    return out


def _project_name(project_root: Path, spec: dict[str, Any]) -> str:
    meta = spec.get("meta") or {}
    if isinstance(meta, dict) and meta.get("project_name"):
        return str(meta["project_name"])
    c8o = project_root / "c8oProject.yaml"
    if not c8o.is_file():
        raise FileNotFoundError(f"c8oProject.yaml introuvable: {c8o}")
    data = project_mod.load_yaml(c8o)
    name = project_mod.project_name_from_yaml(data)
    if not name:
        raise ValueError(
            "Impossible de déduire le nom de projet depuis c8oProject.yaml ; "
            "définissez meta.project_name dans le fichier .test.yaml"
        )
    return name


def _build_url(base: str, project: str, sequence: str) -> str:
    b = base.rstrip("/")
    return URL_PATTERN.format(
        base=b,
        project=quote(project, safe=""),
        sequence=quote(sequence, safe=""),
    )


def _flatten_for_form(data: dict[str, Any]) -> dict[str, str]:
    """Convertit input en paramètres form (valeurs JSON pour structures imbriquées)."""
    flat: dict[str, str] = {}
    for k, v in data.items():
        if isinstance(v, (dict, list)):
            flat[k] = json.dumps(v, ensure_ascii=False)
        else:
            flat[k] = str(v)
    return flat


def _parse_response_body(body: str) -> Any:
    body = body.strip()
    if not body:
        return {}
    if body.startswith("{") or body.startswith("["):
        try:
            return json.loads(body)
        except json.JSONDecodeError:
            pass
    # Extraire un JSON dans du XML / texte
    m = re.search(r"(\{[\s\S]*\}|\[[\s\S]*\])", body)
    if m:
        try:
            return json.loads(m.group(1))
        except json.JSONDecodeError:
            pass
    return {"_raw": body}


def _compare_expected(actual: Any, expected: dict[str, Any], prefix: str = "") -> list[str]:
    diffs: list[str] = []
    for k, ev in expected.items():
        key = f"{prefix}.{k}" if prefix else k
        av = actual.get(k) if isinstance(actual, dict) else None
        if isinstance(ev, dict) and isinstance(av, dict):
            diffs.extend(_compare_expected(av, ev, key))
        elif ev != av:
            diffs.append(f"{key}: attendu {ev!r}, obtenu {av!r}")
    return diffs


def _assert_safe_ast(node: ast.AST) -> None:
    """Interdit imports et accès dangereux ; autorise comparaisons sur « result » et len()."""

    for sub in ast.walk(node):
        if isinstance(
            sub,
            (
                ast.NamedExpr,
                ast.Lambda,
                ast.Await,
                ast.Yield,
                ast.GeneratorExp,
                ast.Import,
                ast.ImportFrom,
            ),
        ):
            raise ValueError("Construction non autorisée dans assertion")
        if isinstance(sub, ast.Name):
            if sub.id not in ("result", "len", "True", "False", "None"):
                raise ValueError(f"Identifiant non autorisé dans assertion: {sub.id!r}")
        elif isinstance(sub, ast.Attribute):
            if sub.attr.startswith("_"):
                raise ValueError("Accès aux attributs « _ » interdit dans assertion")
        elif isinstance(sub, ast.Call):
            if isinstance(sub.func, ast.Name):
                if sub.func.id != "len":
                    raise ValueError("Seul len() est autorisé comme fonction globale")
            elif isinstance(sub.func, ast.Attribute):
                if sub.func.attr not in ("get", "keys", "values", "items"):
                    raise ValueError(
                        "Seules les méthodes .get, .keys, .values, .items sont autorisées"
                    )
            else:
                raise ValueError("Appel de fonction non autorisé dans assertion")


def _eval_assertion_safe(expr: str, result: Any) -> bool:
    tree = ast.parse(expr, mode="eval")
    _assert_safe_ast(tree)
    env: dict[str, Any] = {"result": result, "len": len}
    return bool(
        eval(compile(tree, "<assertion>", "eval"), {"__builtins__": {}}, env)
    )


def _run_assertions(spec: dict[str, Any], result: Any) -> list[str]:
    assertions = spec.get("assertions")
    if not assertions:
        return []
    if not isinstance(assertions, list):
        return ["assertions doit être une liste"]
    errors: list[str] = []
    for i, expr in enumerate(assertions):
        if not isinstance(expr, str):
            errors.append(f"assertion[{i}] doit être une chaîne")
            continue
        try:
            if not _eval_assertion_safe(expr.strip(), result):
                errors.append(f"assertion[{i}] fausse: {expr!r}")
        except Exception as e:
            errors.append(f"assertion[{i}] erreur: {e}")
    return errors


def execute_sequence_http(
    project_root: Path,
    project_name: str,
    sequence: str,
    variables: dict[str, Any],
    *,
    base_url: str | None = None,
    timeout: float = 120.0,
) -> tuple[int, Any, str]:
    """POST vers le requestable séquence ; retourne (http_code, json_ou_objet, body_brut)."""
    base = (base_url or DEFAULT_BASE_URL).rstrip("/")
    url = _build_url(base, project_name, sequence)
    payload = _flatten_for_form(variables).encode("utf-8")
    req = Request(
        url,
        data=payload,
        method="POST",
        headers={
            "Content-Type": "application/x-www-form-urlencoded",
            "Accept": "application/json, application/xml;q=0.9, */*;q=0.8",
        },
    )
    try:
        with urlopen(req, timeout=timeout) as resp:
            raw = resp.read().decode("utf-8", errors="replace")
            code = resp.getcode()
    except HTTPError as e:
        raw = e.read().decode("utf-8", errors="replace") if e.fp else ""
        return e.code, _parse_response_body(raw), raw
    except URLError as e:
        raise OSError(f"Connexion HTTP échouée ({url}): {e}") from e

    parsed = _parse_response_body(raw)
    return code, parsed, raw


def run_project_tests(
    project_root: Path,
    *,
    execute: bool = False,
    base_url: str | None = None,
) -> dict[str, Any]:
    """
    Exécute tous les ``*.test.yaml`` sous ``_c8oProject/tests/``.

    * ``execute=False`` (défaut) : validation YAML + si ``meta.mock_response_file``
      est défini, comparaison sur le mock ; sinon statut SKIPPED pour l’exécution.
    * ``execute=True`` : appel HTTP au moteur (CONVERTIGO_TEST_BASE_URL ou défaut local).
    """
    root = project_root.resolve()
    files = find_test_files(root)
    results: list[dict[str, Any]] = []
    passed = failed = skipped = 0

    if not files:
        return {
            "ok": True,
            "summary": {
                "passed": 0,
                "failed": 0,
                "skipped": 0,
                "files": 0,
                "note": "Aucun fichier _c8oProject/tests/*.test.yaml",
            },
            "results": [],
        }

    bu = base_url or DEFAULT_BASE_URL

    for tf in files:
        rel = tf.relative_to(root).as_posix()
        try:
            spec = _load_yaml(tf)
            _validate_spec(spec, tf)
        except Exception as e:
            failed += 1
            results.append(
                {
                    "file": rel,
                    "name": tf.stem,
                    "status": "FAILED",
                    "message": f"YAML / schéma: {e}",
                    "execution_mode": "error",
                }
            )
            continue

        seq = str(spec["sequence"])
        inp = spec["input"]
        exp = spec["expected"]
        meta = spec.get("meta") if isinstance(spec.get("meta"), dict) else {}

        try:
            pname = _project_name(root, spec)
        except Exception as e:
            failed += 1
            results.append(
                {
                    "file": rel,
                    "name": tf.stem,
                    "status": "FAILED",
                    "message": str(e),
                    "execution_mode": "error",
                }
            )
            continue

        meta_base = meta.get("base_url") if meta.get("base_url") else bu
        mock_rel = meta.get("mock_response_file")

        actual: Any = None
        http_code: int | None = None
        mode: str

        if execute:
            try:
                http_code, actual, _raw = execute_sequence_http(
                    root,
                    pname,
                    seq,
                    inp,
                    base_url=str(meta_base),
                )
                mode = "http"
                if http_code >= 400:
                    failed += 1
                    results.append(
                        {
                            "file": rel,
                            "name": tf.stem,
                            "sequence": seq,
                            "status": "FAILED",
                            "message": f"HTTP {http_code}",
                            "http_status": http_code,
                            "diff": [str(actual)],
                            "execution_mode": mode,
                        }
                    )
                    continue
            except OSError as e:
                failed += 1
                results.append(
                    {
                        "file": rel,
                        "name": tf.stem,
                        "status": "FAILED",
                        "message": str(e),
                        "execution_mode": "http",
                    }
                )
                continue
        elif mock_rel:
            mock_path = (tf.parent / str(mock_rel)).resolve()
            if not mock_path.is_file():
                mock_path = (root / str(mock_rel)).resolve()
            if not mock_path.is_file():
                failed += 1
                results.append(
                    {
                        "file": rel,
                        "name": tf.stem,
                        "status": "FAILED",
                        "message": f"mock_response_file introuvable: {mock_rel}",
                        "execution_mode": "mock",
                    }
                )
                continue
            text = mock_path.read_text(encoding="utf-8")
            actual = json.loads(text)
            mode = "mock"
        else:
            skipped += 1
            results.append(
                {
                    "file": rel,
                    "name": tf.stem,
                    "sequence": seq,
                    "status": "SKIPPED",
                    "message": "Mode validate-only : pas d'exécution HTTP ni mock_response_file",
                    "execution_mode": "validate_only",
                }
            )
            continue

        if not isinstance(actual, dict):
            failed += 1
            results.append(
                {
                    "file": rel,
                    "name": tf.stem,
                    "status": "FAILED",
                    "message": "Réponse JSON non objet ; impossible de comparer expected",
                    "diff": [repr(actual)[:500]],
                    "execution_mode": mode,
                    "http_status": http_code,
                }
            )
            continue

        diffs = _compare_expected(actual, exp)
        if diffs:
            failed += 1
            results.append(
                {
                    "file": rel,
                    "name": tf.stem,
                    "sequence": seq,
                    "status": "FAILED",
                    "message": "expected ne correspond pas",
                    "diff": diffs,
                    "execution_mode": mode,
                    "http_status": http_code,
                }
            )
            continue

        assert_errs = _run_assertions(spec, actual)
        if assert_errs:
            failed += 1
            results.append(
                {
                    "file": rel,
                    "name": tf.stem,
                    "sequence": seq,
                    "status": "FAILED",
                    "message": "assertions",
                    "diff": assert_errs,
                    "execution_mode": mode,
                    "http_status": http_code,
                }
            )
            continue

        passed += 1
        results.append(
            {
                "file": rel,
                "name": tf.stem,
                "sequence": seq,
                "status": "PASSED",
                "message": "OK",
                "execution_mode": mode,
                "http_status": http_code,
            }
        )

    summary = {
        "passed": passed,
        "failed": failed,
        "skipped": skipped,
        "files": len(files),
    }
    return {
        "ok": failed == 0,
        "summary": summary,
        "results": results,
    }


def format_report(report: dict[str, Any], *, json_mode: bool = False) -> str:
    """Représentation texte (json_mode réservé pour extensions)."""
    lines: list[str] = []
    for r in report.get("results", []):
        st = r.get("status", "?")
        icon = "PASSED ✅" if st == "PASSED" else "FAILED ❌" if st == "FAILED" else "SKIPPED ⏭️"
        lines.append(f"{icon}  {r.get('file', '')}  ({r.get('name', '')})")
        if r.get("message"):
            lines.append(f"     {r['message']}")
        for d in r.get("diff") or []:
            lines.append(f"     · {d}")
    lines.append("")
    s = report.get("summary", {})
    lines.append(
        f"Résumé: passed={s.get('passed', 0)} failed={s.get('failed', 0)} skipped={s.get('skipped', 0)}"
    )
    return "\n".join(lines)
