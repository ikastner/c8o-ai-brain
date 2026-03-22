# Playbook — Optimiser sans casser le projet

L’optimisation a un **coût** : complexité et risque de régression. Toujours **mesurer** ou cibler un symptôme (lent, lourd, trop de requêtes).

## 1. Cohérence de versions (prérequis)

- Ne pas « optimiser » en important des libs d’une autre ligne **8.3 / 8.4** sans migration complète.

## 2. Côté séquences

- Réduire les allers-retours réseau : regrouper les appels, mettre en cache côté serveur si le modèle le permet.
- Éviter les steps redondants ; documenter les séquences **chaudes** (profil si besoin).

## 3. Côté NGX / Mobile Builder

- **Lazy load** de pages ou segments si le template le supporte (selon architecture du projet).
- Composants lourds (grilles, éditeurs) : réutiliser des **composants documentés** (dépôts de référence ou ton propre catalogue) plutôt que réinventer.

## 4. Côté build / Gradle

- Wrapper et cache Gradle à jour ; éviter `clean` systématique en CI.
- Ne pas multiplier les tâches `generateMobileBuilder` sans besoin.

## 5. Documentation

- Noter dans `LESSONS.md` si une optimisation a **contre-intuitivement** cassé le chargement ou la compatibilité.
