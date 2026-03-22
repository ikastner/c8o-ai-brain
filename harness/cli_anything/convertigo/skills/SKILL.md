---
name: cli-anything-convertigo
description: >-
  Harness CLI pour projets Convertigo low-code : lecture/écriture des fichiers projet
  (c8oProject.yaml, _c8oProject), introspection, et exécution Gradle (plugin moteur
  load, export, car, deploy) pour agents IA.
---

# cli-anything-convertigo

Automatisation de projets **Convertigo** sans Studio : manipulation des fichiers sources et enchaînement des tâches **Gradle** alignées sur le moteur (`com.convertigo.gradle`).

Dans **c8o-ai-brain**, ce harness est la couche **preuve** du système expert : voir `SYSTEM.md` et `knowledge/learning/reasoning-loop.md` pour la méthode complète.

## Installation

Depuis une copie de **c8o-ai-brain** :

```bash
cd c8o-ai-brain/harness && pip install -e .
```

Ou depuis le dépôt amont [CLI-Anything](https://github.com/HKUDS/CLI-Anything) : `pip install git+https://github.com/HKUDS/CLI-Anything.git#subdirectory=convertigo/agent-harness`

## Prérequis

- Racine de projet contenant `c8oProject.yaml`
- Pour les tâches moteur : `gradlew` / `gradle` / `CONVERTIGO_GRADLEW` + fichiers Gradle fournis par **Convertigo Studio**

## Usage agent

1. **Toujours** utiliser `--json` pour les sorties structurées.
2. Fixer la racine avec `--project` ou `CONVERTIGO_PROJECT`.
3. **Inspecter** avant de modifier : `project info`, `fs read`, `fs list`.
4. **Gradle** : `engine doctor` puis `engine run -- <tâche>` (ex. `load`, `export`, `car`).

### Variables d’environnement

- `CONVERTIGO_PROJECT` : racine du projet Convertigo
- `CONVERTIGO_GRADLEW` : chemin vers un `gradlew` externe
- `CONVERTIGO_PROJECT_SEARCH_ROOT` : démarrer la recherche de `c8oProject.yaml` depuis ce dossier
