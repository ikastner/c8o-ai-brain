# Playbook — Concevoir une application Convertigo de A à Z

## Phase 0 — Cadrage

- Besoin métier, **périmètre**, utilisateurs, hors périmètre.
- **Identifier** dans le workspace : projet(s) applicatif(s), éventuel(s) projet(s) de **bibliothèque NGX** et de **bibliothèque de séquences** — noms et chemins lus dans **`c8oProject.yaml`**, pas supposés.
- **Version** : aligner `↑convertigo`, plugin Gradle, `mobilebuilder_tpl_*` (voir `templates/versions-manifest.yaml`).

## Phase 1 — Modèle de données & API

- Entités, flux, sources (SQL, HTTP, FullSync, etc.).
- Connecteurs et séquences **réutilisables** dans le projet de bibliothèque backend **référencé** (si présent) ; logique **spécifique** dans le projet applicatif concerné.

## Phase 2 — Contrat front ↔ back

- Pour chaque action UI : **requestable**, noms de variables (`UIControlVariable`), format JSON/XML attendu.
- Documenter les **contrats** dans les commentaires de séquence ou une fiche courte dans le repo.

## Phase 3 — NGX

- Atomic Design ; réutiliser des patterns documentés (`knowledge/`, dépôts de référence) avant de dupliquer.
- Pages sous `ApplicationComponent` ; `UIUseShared` avec QNames cohérents avec les **noms de projets réellement chargés**.

## Phase 4 — Intégration continue locale

- `engine run -- load` à chaque jalon significatif.
- `generateMobileBuilder` / `compileMobileBuilder` selon le pipeline du projet.

## Phase 5 — Qualité & livraison

- Parcours utilisateur critique, cas limites, messages d’erreur.
- **MCP** : introspection des objets si besoin (ne pas improviser hors contrat `tools_*`).

## Livrables attendus

- Projet chargeable (`load` OK), documentation minimale (README app ou section wiki), et **mémoire** : si piège rencontré, entrée dans `knowledge/memory/LESSONS.md`.
