# Patterns — bibliothèques NGX étendues (type librairie communautaire)

> Les **noms de projets** dans ton workspace viennent de **`c8oProject.yaml`** ; ce document décrit des patterns **génériques**, pas un nom de dossier imposé.

Référence illustrative (hors workspace possible) : dépôt **c8oprj-lib-extended-components-ui-ngx** — composants NGX avancés (grilles, upload, éditeurs).

## Principes

- **Réutiliser** avant d’inventer : AG Grid, DropZone, éditeurs riches, sélecteurs, démos ngx.
- **QName** : `NomProjet.MobileApplication.Application.MonComposant` dans `UIUseShared.sharedcomponent` une fois le projet référencé dans `c8oProject.yaml`.
- **Variables / événements** : lire le README du dépôt et les pages démo (`mobilePages/`) pour les bindings attendus.

## Intégration dans ton app

1. Ajouter une **référence de projet** Convertigo vers la bibliothèque NGX concernée (entrée **`↓project`** / équivalent dans `c8oProject.yaml`, nom **choisi par ton équipe**).
2. Dans `mobileNgxApp.yaml`, enregistrer les segments si la page est exposée.
3. Lancer **`load`** puis génération Mobile Builder / compile pour valider.

## Cas fréquents

- **Listes / tableaux** : patterns AG Grid (colonnes, sources, actions).
- **Fichiers** : DropZone + séquences d’upload côté backend.
- **Édition texte** : éditeurs type TinyMCE — vérifier dépendances et styles Ionic.

## Alignement version

- Vérifier que la lib **8.4** n’est pas branchée sur un projet **8.3** sans migration (voir `templates/versions-manifest.yaml`).
