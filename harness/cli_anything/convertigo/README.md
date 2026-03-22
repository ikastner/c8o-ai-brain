# Convertigo CLI (cli-anything-convertigo)

Interface en ligne de commande pour automatiser des **projets Convertigo** (fichiers `c8oProject.yaml`, `_c8oProject/**/*.yaml`, Ionic sous `_private/ionic`, etc.) et enchaîner les tâches **Gradle** du plugin moteur (`load`, `export`, `car`, `deploy`, …).

Ce package est fourni dans le dépôt **c8o-ai-brain** (`harness/`).

## Prérequis

- Python 3.10+
- Dépendances : `click`, `PyYAML`, `prompt-toolkit` (REPL)
- Projet valide avec `c8oProject.yaml` à la racine
- Pour `engine run` : `settings.gradle` + `build.gradle` + wrapper Gradle, plugin `convertigo` résolvable (voir `CONVERTIGO.md` à la racine du harness).

## Installation

```bash
cd c8o-ai-brain/harness
pip install -e .
```

## Variables d’environnement

| Variable | Rôle |
|----------|------|
| `CONVERTIGO_PROJECT` | Racine du projet si `--project` est omis |
| `CONVERTIGO_GRADLEW` | Chemin absolu vers un `gradlew` ; le CLI ajoute `-p <projet>` |
| `CONVERTIGO_PROJECT_SEARCH_ROOT` | Point de départ pour trouver `c8oProject.yaml` |

## Commandes (agents)

Toujours préférer `--json` pour parser la sortie.

```bash
cli-anything-convertigo --project /abs/chemin/projet --json project info
cli-anything-convertigo --json fs read c8oProject.yaml
cli-anything-convertigo --json engine doctor
cli-anything-convertigo engine run -- load
```

## Tests

```bash
cd harness
pip install -e ".[dev]"
# optionnel : export CONVERTIGO_TEST_PROJECT=/chemin/vers/projet_avec_c8oProject_yaml
python -m pytest cli_anything/convertigo/tests/ -v
```

## Version

1.0.0
