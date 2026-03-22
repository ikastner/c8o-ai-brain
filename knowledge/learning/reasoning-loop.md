# Boucle de raisonnement (OODA adaptée au low-code Convertigo)

Utiliser cette boucle pour **toute** fonctionnalité non triviale ou correction de bug.

## 1. Observer (O)

- Lire `c8oProject.yaml` : `↑convertigo`, références de projets, template NGX implicite.
- Inventaire rapide : `cli-anything-convertigo --json project info` (si harness installé).
- Contexte utilisateur : écran, séquence, connecteur, données.

## 2. Orienter (O)

- Choisir la **couche** fautive probable : front NGX, séquence, connecteur, schéma, version moteur.
- Croiser avec `templates/versions-manifest.yaml` (8.3 vs 8.4).
- Chercher un **précédent** dans `knowledge/memory/LESSONS.md` ou les playbooks.

## 3. Décider (D)

- Formuler une **hypothèse unique** testable (ex. « le nom du requestable ne correspond pas au `CallSequenceAction` »).
- Lister les **fichiers** à toucher (minimal) et les **risques** (régression sur autre page).

## 4. Agir (A)

- Appliquer le changement le plus petit possible.
- **Prouver** : `engine doctor` → `engine run -- load` ; si applicable, étapes Mobile Builder ou exécution MCP contrôlée.

## 5. Capitaliser (C) — obligatoire si échec ou surprise

- Ajouter une entrée dans `knowledge/memory/LESSONS.md` : symptôme, cause racine, correctif, prévention.

## Garde-fous (non négociables)

- Pas de modification massive de `_c8oProject/*.yaml` sans **sauvegarde** ou branche Git.
- Pas de « ça devrait marcher » sans **preuve** Gradle ou trace moteur.
- En cas de doute de version : **aligner** moteur + plugin + template avant d’ajouter des libs externes.
