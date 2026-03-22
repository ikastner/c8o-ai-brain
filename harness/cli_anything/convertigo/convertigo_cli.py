#!/usr/bin/env python3
"""Convertigo CLI — Fichiers projet + Gradle (plugin moteur) pour agents IA.

Usage:
    cli-anything-convertigo --project /path/to/mon_projet project info
    cli-anything-convertigo --json project audit
    cli-anything-convertigo project test
    cli-anything-convertigo project impact MySequence
    cli-anything-convertigo engine doctor --audit
    cli-anything-convertigo engine run -- load
    cli-anything-convertigo fs read _c8oProject/mobileNgxApp.yaml
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path
from typing import Any, Optional

import click

from cli_anything.convertigo.core import audit as audit_mod
from cli_anything.convertigo.core import audit_fix as audit_fix_mod
from cli_anything.convertigo.core import engine as engine_mod
from cli_anything.convertigo.core import files as files_mod
from cli_anything.convertigo.core import fix_offer as fix_offer_mod
from cli_anything.convertigo.core import memory as memory_mod
from cli_anything.convertigo.core import indexer as indexer_mod
from cli_anything.convertigo.core import project as project_mod
from cli_anything.convertigo.core import tester as tester_mod

_json_output = False
_repl_mode = False


def _resolve_project(project_opt: Optional[str]) -> Path:
    if project_opt:
        return Path(project_opt).expanduser().resolve()
    env = os.environ.get("CONVERTIGO_PROJECT")
    if env:
        return Path(env).expanduser().resolve()
    return project_mod.find_project_root()


def _root_from_ctx(ctx: click.Context) -> Path:
    """Remonte jusqu'au groupe racine pour lire ``project_opt``."""
    c: Optional[click.Context] = ctx
    while c is not None:
        if c.params and "project_opt" in c.params:
            return _resolve_project(c.params.get("project_opt"))
        c = c.parent
    raise RuntimeError("Contexte CLI invalide (project_opt manquant).")


def output(data: Any, message: str = "") -> None:
    if _json_output:
        click.echo(json.dumps(data, indent=2, default=str, ensure_ascii=False))
        return
    if message:
        click.echo(message)
    if isinstance(data, dict):
        _print_dict(data)
    elif isinstance(data, list):
        for item in data:
            click.echo(f"  {item}")
    else:
        click.echo(str(data))


def _print_dict(d: dict, indent: int = 0) -> None:
    prefix = "  " * indent
    for k, v in d.items():
        if isinstance(v, dict):
            click.echo(f"{prefix}{k}:")
            _print_dict(v, indent + 1)
        elif isinstance(v, list):
            click.echo(f"{prefix}{k}:")
            for i in v:
                click.echo(f"{prefix}  - {i}")
        else:
            click.echo(f"{prefix}{k}: {v}")


def handle_error(func):
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except (FileNotFoundError, NotADirectoryError) as e:
            _emit_err(str(e), "file_not_found")
        except ValueError as e:
            _emit_err(str(e), "value_error")
        except OSError as e:
            _emit_err(str(e), "os_error")

    wrapper.__name__ = func.__name__
    wrapper.__doc__ = func.__doc__
    return wrapper


def _emit_err(msg: str, typ: str) -> None:
    if _json_output:
        click.echo(json.dumps({"error": msg, "type": typ}, ensure_ascii=False))
    else:
        click.echo(f"Erreur: {msg}", err=True)
    if not _repl_mode:
        sys.exit(1)


@click.group(invoke_without_command=True)
@click.option("--json", "use_json", is_flag=True, help="Sortie JSON pour les agents")
@click.option(
    "--project",
    "project_opt",
    type=str,
    default=None,
    help="Racine du projet (défaut: CONVERTIGO_PROJECT ou recherche de c8oProject.yaml)",
)
@click.pass_context
def cli(ctx: click.Context, use_json: bool, project_opt: Optional[str]) -> None:
    """Harness CLI-Anything pour projets Convertigo (fichiers + Gradle)."""
    global _json_output
    _json_output = use_json
    ctx.ensure_object(dict)
    ctx.obj["project_opt"] = project_opt
    if ctx.invoked_subcommand is None:
        click.echo(ctx.get_help())


@cli.group()
def project():
    """Métadonnées et inventaire du projet Convertigo."""
    pass


@project.command("info")
@click.pass_context
@handle_error
def project_info(ctx: click.Context):
    """Résumé: moteur déclaré, nom de projet, fichiers _c8oProject."""
    root = _root_from_ctx(ctx)
    data = project_mod.info_dict(root)
    output(data)


@project.command("paths")
@click.pass_context
@handle_error
def project_paths(ctx: click.Context):
    """Chemins clés relatifs à la racine."""
    root = _root_from_ctx(ctx)
    data = {
        "root": str(root),
        "c8oProject_yaml": str(root / "c8oProject.yaml"),
        "_c8oProject": str(root / "_c8oProject"),
        "_private_ionic": str(root / "_private" / "ionic"),
        "DisplayObjects_mobile": str(root / "DisplayObjects" / "mobile"),
    }
    output(data)


@project.command("audit")
@click.pass_context
@click.option(
    "--fix",
    "audit_fix",
    is_flag=True,
    help="Proposer de passer les séquences SEC001 en accessibility: Private.",
)
@click.option(
    "--yes",
    "fix_yes",
    is_flag=True,
    help="Avec --fix, appliquer sans confirmation.",
)
@handle_error
def project_audit(ctx: click.Context, audit_fix: bool, fix_yes: bool):
    """Audit sécurité des YAML (_c8oProject) : Public+SQL dangereux, HttpConnector statique."""
    root = _root_from_ctx(ctx)
    ar = audit_mod.audit_project(root)
    result: dict[str, Any] = dict(ar)
    if audit_fix and ar.get("has_critical"):
        result.update(
            audit_fix_mod.offer_audit_private_fixes(
                ar,
                root,
                auto_yes=fix_yes,
                json_mode=_json_output,
            )
        )
    output(result)
    if not ar.get("ok", True):
        sys.exit(1)


@project.command("test")
@click.pass_context
@click.option(
    "--execute",
    is_flag=True,
    help="Exécuter les séquences via HTTP (CONVERTIGO_TEST_BASE_URL). Sinon : validation + mocks.",
)
@click.option(
    "--base-url",
    type=str,
    default=None,
    help="URL de base du serveur Convertigo (défaut : CONVERTIGO_TEST_BASE_URL ou localhost).",
)
@handle_error
def project_test(
    ctx: click.Context,
    execute: bool,
    base_url: Optional[str],
):
    """Tests fonctionnels *.test.yaml dans _c8oProject/tests/ (Sequence-Test-Runner)."""
    root = _root_from_ctx(ctx)
    report = tester_mod.run_project_tests(
        root,
        execute=execute,
        base_url=base_url,
    )
    if _json_output:
        output(report)
    else:
        click.echo(tester_mod.format_report(report, json_mode=False), err=False)
    if not report.get("ok", True):
        sys.exit(1)


@project.command("impact")
@click.argument("symbol")
@click.pass_context
@handle_error
def project_impact(ctx: click.Context, symbol: str):
    """Liste les fichiers qui référencent un symbole (séquence, connecteur, etc.)."""
    root = _root_from_ctx(ctx)
    data = indexer_mod.impact(root, symbol.strip())
    output(data)


@project.command("rename")
@click.argument("old_name")
@click.argument("new_name")
@click.pass_context
@click.option(
    "--dry-run",
    is_flag=True,
    help="Afficher les remplacements sans écrire sur le disque.",
)
@click.option(
    "--no-test",
    is_flag=True,
    help="Ne pas lancer project test après renommage.",
)
@click.option(
    "--no-rename-file",
    is_flag=True,
    help="Ne pas renommer _c8oProject/sequences/{old}.yaml si présent.",
)
@click.option(
    "--execute-tests",
    is_flag=True,
    help="project test --execute (HTTP) au lieu du mode défaut.",
)
@handle_error
def project_rename(
    ctx: click.Context,
    old_name: str,
    new_name: str,
    dry_run: bool,
    no_test: bool,
    no_rename_file: bool,
    execute_tests: bool,
):
    """Renommage chirurgical d’un symbole + mise à jour des références + project test."""
    root = _root_from_ctx(ctx)
    result: dict[str, Any] = indexer_mod.rename_symbol(
        root,
        old_name.strip(),
        new_name.strip(),
        dry_run=dry_run,
        rename_file=not no_rename_file,
    )
    test_report: dict[str, Any] | None = None
    if not dry_run and not no_test:
        test_report = indexer_mod.run_tests_after_rename(
            root, execute=execute_tests
        )
        result["test_report"] = test_report
    if _json_output:
        output(result)
    else:
        click.echo(
            f"Renommage {old_name!r} → {new_name!r} "
            f"({'dry-run' if dry_run else 'appliqué'}) — "
            f"{result.get('total_replacements', 0)} remplacement(s), "
            f"{len(result.get('files_modified', []))} fichier(s).",
            err=False,
        )
        if result.get("sequence_file_renamed"):
            click.echo(f"  Fichier séquence : {result['sequence_file_renamed']}", err=False)
        for d in result.get("details", []):
            click.echo(f"  · {d['file']} ({d['replacements']} subst.)", err=False)
        if test_report:
            click.echo(tester_mod.format_report(test_report, json_mode=False), err=False)
    if test_report is not None and not test_report.get("ok", True):
        sys.exit(1)


@cli.group("fs")
def fs_group():
    """Lecture / écriture de fichiers sous la racine du projet (sécurisé)."""
    pass


@fs_group.command("read")
@click.argument("path")
@click.pass_context
@handle_error
def fs_read(ctx: click.Context, path: str):
    """Affiche le contenu texte d'un fichier relatif à la racine."""
    root = _root_from_ctx(ctx)
    text = files_mod.read_text(root, path)
    if _json_output:
        output({"path": path, "content": text})
    else:
        click.echo(text)


@fs_group.command("write")
@click.argument("path")
@click.option("--content", type=str, default=None, help="Contenu (sinon stdin)")
@click.pass_context
@handle_error
def fs_write(ctx: click.Context, path: str, content: Optional[str]):
    """Écrit un fichier (crée les répertoires parents si besoin)."""
    root = _root_from_ctx(ctx)
    body = content
    if body is None:
        body = sys.stdin.read()
    files_mod.write_text(root, path, body)
    out = {"path": path, "bytes": len(body.encode("utf-8"))}
    output(out, "Écrit OK.")


@fs_group.command("list")
@click.argument("path", default="")
@click.option("--pattern", default=None, help="Filtre sous-chaîne sur le nom")
@click.pass_context
@handle_error
def fs_list(ctx: click.Context, path: str, pattern: Optional[str]):
    """Liste un niveau de répertoire (chemins relatifs)."""
    root = _root_from_ctx(ctx)
    names = files_mod.list_dir(root, path, pattern=pattern)
    if _json_output:
        output({"path": path or ".", "entries": names})
    else:
        for n in names:
            click.echo(n)


@cli.group()
def engine():
    """Gradle + plugin Convertigo (load, export, car, …)."""
    pass


@engine.command("doctor")
@click.pass_context
@click.option(
    "--audit",
    "with_audit",
    is_flag=True,
    help="Inclure project audit (SEC001/SEC002 sur _c8oProject).",
)
@handle_error
def engine_doctor(ctx: click.Context, with_audit: bool):
    """Vérifie gradlew / gradle, c8oProject.yaml, mémoire LESSONS.md ; optionnellement audit."""
    root = _root_from_ctx(ctx)
    data = engine_mod.doctor(root)
    data.update(memory_mod.brain_memory_status(root))
    if with_audit:
        data["audit"] = audit_mod.audit_project(root)
    output(data)


@engine.command("tasks")
@handle_error
def engine_tasks():
    """Liste les noms de tâches Gradle documentées (plugin Convertigo)."""
    data = {"tasks": list(engine_mod.DEFAULT_TASKS)}
    output(data)


@engine.command("run")
@click.pass_context
@click.option(
    "--fix",
    "fix_mode",
    is_flag=True,
    help="Après échec de «load» : audit SEC001 + proposition accessibility: Private ; puis correctif gradlew (LESSONS.md).",
)
@click.option(
    "--yes",
    "fix_yes",
    is_flag=True,
    help="Avec --fix, exécuter le premier correctif sans confirmation.",
)
@click.argument("gradle_args", nargs=-1, required=True)
@handle_error
def engine_run(
    ctx: click.Context,
    fix_mode: bool,
    fix_yes: bool,
    gradle_args: tuple[str, ...],
):
    """Exécute Gradle: ``engine run -- load`` ou ``engine run --fix -- load``."""
    root = _root_from_ctx(ctx)
    cp = engine_mod.run_gradle(root, gradle_args)
    result: dict[str, Any] = {
        "returncode": cp.returncode,
        "stdout": cp.stdout,
        "stderr": cp.stderr,
    }
    load_failed = cp.returncode != 0 and any(a.lower() == "load" for a in gradle_args)
    if load_failed:
        combined = f"{cp.stderr or ''}\n{cp.stdout or ''}"
        lp = memory_mod.resolve_lessons_path(root)
        result["memory_suggestions"] = memory_mod.suggest_lessons_for_error(combined, lp)
        if fix_mode:
            ar = audit_mod.audit_project(root)
            result["audit"] = ar
            if ar.get("has_critical"):
                result.update(
                    audit_fix_mod.offer_audit_private_fixes(
                        ar,
                        root,
                        auto_yes=fix_yes,
                        json_mode=_json_output,
                    )
                )
            props = fix_offer_mod.collect_fix_proposals(result["memory_suggestions"], root)
            result["fix_proposals"] = props
            fix_out = fix_offer_mod.offer_and_maybe_run_fix(
                props,
                project_root=root,
                auto_yes=fix_yes,
                json_mode=_json_output,
            )
            result.update(fix_out)
    if _json_output:
        output(result)
    else:
        if cp.stdout:
            click.echo(cp.stdout, nl=False)
        if cp.stderr:
            click.echo(cp.stderr, nl=False, err=True)
        if load_failed and result.get("memory_suggestions") and not _json_output:
            click.echo(
                "\n--- Mémoire (LESSONS.md) — pistes possibles ---",
                err=True,
            )
            for s in result["memory_suggestions"]:
                click.echo(f"  [score={s['score']}] {s['title']}", err=True)
                click.echo(f"      {s['excerpt']}", err=True)
                if s.get("correctif"):
                    click.echo(f"      Correctif : {s['correctif'][:200]}", err=True)
        if load_failed and fix_mode and not _json_output:
            if result.get("audit_fix_status"):
                click.echo(f"\n[--fix] Audit / Private : {result.get('audit_fix_status')}", err=True)
            if result.get("fix_status"):
                click.echo(f"\n[--fix] Gradle : {result.get('fix_status')}", err=True)
            if result.get("fix_output"):
                click.echo(result["fix_output"], err=True, nl=False)
    if cp.returncode != 0:
        sys.exit(cp.returncode)


@cli.command()
@click.pass_context
@handle_error
def repl(ctx: click.Context):
    """REPL interactif (sous-commandes Click)."""
    from cli_anything.convertigo.utils.repl_skin import ReplSkin

    global _repl_mode
    _repl_mode = True
    try:
        root = _root_from_ctx(ctx)
    except FileNotFoundError as e:
        _emit_err(str(e), "no_project")
        return

    skin = ReplSkin("convertigo", version="1.0.0")
    skin.print_banner()
    pt_session = skin.create_prompt_session()
    _repl_commands = {
        "project": "info | paths | audit | test | impact | rename",
        "fs": "read|write|list",
        "engine": "doctor|tasks|run",
        "help": "Aide",
        "quit": "Quitter",
    }
    proj_flag = ["--project", str(root)]
    while True:
        try:
            line = skin.get_input(pt_session, project_name=str(root), modified=False)
            if not line:
                continue
            low = line.strip().lower()
            if low in ("quit", "exit", "q"):
                skin.print_goodbye()
                break
            if low == "help":
                skin.help(_repl_commands)
                continue
            args = line.split()
            try:
                cli.main([*proj_flag, *args], standalone_mode=False)
            except SystemExit:
                pass
            except click.exceptions.UsageError as e:
                skin.warning(f"Usage: {e}")
            except Exception as e:
                skin.error(str(e))
        except (EOFError, KeyboardInterrupt):
            skin.print_goodbye()
            break
    _repl_mode = False


def main() -> None:
    cli(obj={})


if __name__ == "__main__":
    main()
