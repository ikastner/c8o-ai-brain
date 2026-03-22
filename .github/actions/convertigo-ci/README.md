# Composite Action `convertigo-ci`

Automatise sur un dépôt contenant un projet Convertigo :

1. **Audit** — écrit `audit.json` (règles SEC001 / SEC002 du harness) et fait échouer le job selon les entrées `fail-on-audit-*`.
2. **Tests de séquences** — `project test` (fichiers `_c8oProject/tests/*.test.yaml`) ; par défaut **validation + mocks** sans moteur (`run-sequence-tests: validate`). Utiliser `execute` pour un moteur joignable (HTTP sur `CONVERTIGO_TEST_BASE_URL`).
3. **Build** — `cli-anything-convertigo engine run -- <gradle-tasks>` (défaut : `load`).
4. **Release notes** — Markdown combinant la synthèse d’audit et l’historique Git (commits conventionnels), pour une lecture humaine ou pour enrichir une release GitHub.

## Prérequis

- Le workflow doit exécuter **`actions/checkout`** avant cette action (avec `fetch-depth: 0` si vous voulez des tags fiables pour `compare-base` vide).
- Le répertoire visé par `convertigo-project` doit contenir `c8oProject.yaml` et, pour Gradle, un `gradlew` utilisable ou la variable `CONVERTIGO_GRADLEW` via l’entrée `convertigo-gradlew`.

## Utilisation (même dépôt que c8o-ai-brain)

```yaml
name: Convertigo CI
on:
  push:
    branches: [main]
  workflow_dispatch:

jobs:
  ci:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        with:
          fetch-depth: 0

      - name: Audit, load & release notes
        uses: ./.github/actions/convertigo-ci
        with:
          convertigo-project: ./mon-projet-convertigo
          # brain-root omis → déduit de l’emplacement de l’action
```

## Utilisation depuis un autre dépôt (référence versionnée)

```yaml
      - uses: actions/checkout@v4
        with:
          fetch-depth: 0

      - uses: VOTRE_ORG/c8o-ai-brain/.github/actions/convertigo-ci@v1
        with:
          convertigo-project: .
          brain-root: ${{ github.workspace }}/vendor/c8o-ai-brain
```

Si **c8o-ai-brain** est un sous-module à `vendor/c8o-ai-brain`, checkout le sous-module avant l’action et renseignez `brain-root`.

## Entrées principales

| Entrée | Rôle |
|--------|------|
| `convertigo-project` | Chemin du projet (relatif au workspace ou absolu). |
| `brain-root` | Racine du clone c8o-ai-brain ; vide = auto depuis `GITHUB_ACTION_PATH`. |
| `gradle-tasks` | Tâches Gradle après `--` (ex. `load export`). |
| `convertigo-gradlew` | Chemin vers un `gradlew` externe (clone moteur). |
| `fail-on-audit-critical` | `true` par défaut — échec si SEC001. |
| `fail-on-audit-warning` | `false` par défaut — échec si SEC002. |
| `skip-gradle` | `true` pour audit + notes uniquement. |
| `run-sequence-tests` | `validate` (défaut), `execute` ou `skip`. |
| `compare-base` | Réf Git basse pour les notes ; vide = dernier tag ou `HEAD~1`. |

## Sorties

`brain-root`, `project-root`, `audit-json-path`, `release-notes-path` — utiles pour des jobs suivants (création de release GitHub, commentaire de PR, etc.).

## Personnalisation « IA »

Le script `scripts/generate_release_notes.py` produit un Markdown structuré (audit + commits). Vous pouvez enchaîner un job qui envoie ce fichier et `audit.json` à un LLM pour un résumé exécutif, sans modifier l’action.
