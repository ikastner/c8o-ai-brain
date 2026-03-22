# Patterns — formulaires & viewers (type C8oForms)

> Les **noms de projets** réels sont ceux de **ton** `c8oProject.yaml`. Ce fichier illustre des patterns sur un dépôt de **référence** optionnel.

Référence illustrative : dépôt **C8oForms** — formulaires dynamiques, viewers, services.

## UIUseShared et composition

- **`UIUseShared`** : référence un composant partagé par QName, ex. `C8Oforms.MobileApplication.Application.itemTextViewer`.
- **`UIUseVariable`** : chaque `sharedcomponent` reçoit des variables (`item`, `model`, `redList`, `disabled`) typées via `MobileSmartSourceType` (`script:this.formsList[index]`, etc.).
- **`UIControlDirective`** (ex. `SwitchCase`) : branche l’affichage (checkbox vs autre) en combinant plusieurs `UIUseShared` pour le même type de donnée.

## Conventions utiles

- Pages démo et viewers : voir `_c8oProject/mobilePages/`, `mobileSharedComponents/`.
- **Two-way binding** sur `binding: twoWayBinding` pour synchroniser modèle formulaire et viewer.
- Avant de dupliquer un widget, chercher un **viewer** ou **form** existant (`addUserForm`, `addGroupForm`, …) dans la doc générée (`project.md`) ou les pages YAML.

## Backend / données

- **`FormsService`** et patterns FullSync : analyser les séquences et services référencés dans le projet avant de recréer une chaîne données ↔ UI.
- Harmoniser les noms de variables entre **requestable** et **UIControlVariable** du front.

## Fichiers à ouvrir en priorité

- `c8oProject.yaml` : références de projets (`↓project`, libs, etc.) et version `↑convertigo`.
- `mobileNgxApp.yaml` : arbre `ApplicationComponent`, pages, segments.
- `mobileSharedComponents/*.yaml` : catalogue de composants réutilisables.
