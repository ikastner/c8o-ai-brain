# Playbook — Déboguer une application Convertigo

Ordre **recommandé** pour ne pas perdre de temps.

## 1. Vérifier l’environnement

- `cli-anything-convertigo --json engine doctor` : `CONVERTIGO_GRADLEW`, `gradlew`, `c8oProject.yaml`.
- Cohérence `↑convertigo` / plugin Gradle / template NGX (voir `versions-manifest.yaml`).

## 2. Échec `load` Gradle

- Lire **stderr** en entier : plugin manquant, dépôt Maven, version incompatible.
- Comparer `build.gradle` / `settings.gradle` avec un projet **référence** du même train de version.

## 3. Erreur au chargement projet (Studio / moteur)

- Fichier YAML **mal formé** ou **référence de projet cassée** (projet référencé dans `c8oProject.yaml` absent ou inaccessible).
- Valider les chemins relatifs et les noms de **requestables** dans les `CallSequenceAction`.

## 4. Front NGX (comportement ou build)

- **Binding** : `MobileSmartSourceType`, noms de variables page vs séquence.
- **QName** : `projet.Composant` doit exister et être référencé dans `c8oProject.yaml`.
- **Mobile Builder** : erreurs de compilation TypeScript / template — isoler le dernier fichier modifié.

## 5. Séquences & connecteurs

- Exécuter une **séquence** minimale (MCP `tools_requestable_execute` si disponible) avec paramètres de test.
- Logs : `tools_log_view` ou logs serveur selon ton déploiement.

## 6. Après résolution

- Si la cause était **subtile** (version, typo QName, ordre de steps), **ajouter** une ligne dans `knowledge/memory/LESSONS.md`.
