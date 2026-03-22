# Mémoire du système expert

Ce dossier matérialise l’**auto-apprentissage** : chaque entrée dans `LESSONS.md` est une **leçon** réutilisable (symptôme, cause, correctif, prévention).

## Comment alimenter la mémoire

1. **Script** : `scripts/append-lesson.sh` (ou `append_lesson.py`) avec `--title`, `--context`, `--solution`, optionnellement `--snippet`, `--symptom`, `--cause`, `--prevention`. Définir `C8O_AI_BRAIN` si le script n’est pas lancé depuis le clone.
2. **Manuel** : copier `LESSONS_TEMPLATE.md` ou ajouter une section datée dans `LESSONS.md`.
3. Rester **factuel** : versions (`↑convertigo`), fichiers touchés, extrait d’erreur court.
4. Éviter les données **personnelles** ou secrets (tokens, URLs internes non publiques).

## Évolution

- Tu peux scinder `LESSONS.md` en fichiers par domaine (`lessons-ngx.md`, `lessons-gradle.md`) si le volume augmente ; garde alors un index ici.
