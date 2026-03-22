# c8o-ai-brain — Architecture du système expert Convertigo

Ce dépôt n’est pas seulement une boîte à outils : c’est un **cadre de raisonnement** pour concevoir, déboguer et optimiser des applications Convertigo de bout en bout. Les couches ci-dessous sont **complémentaires** : l’IA et l’humain capitalisent dans `knowledge/memory/` après chaque incident ou décision structurante.

**Onboarding développeur** : installation express, schéma Mermaid, glossaire **`cli-anything-convertigo`** et premier pas sécurisé → **`README.md`**.

## Couches

| Couche | Rôle | Emplacement |
|--------|------|-------------|
| **Méthode** | Boucle observe → hypothèse → preuve → leçon | `knowledge/learning/reasoning-loop.md` |
| **Conception** | Du besoin métier à la livraison (front, back, DevOps) | `knowledge/playbooks/design-lifecycle.md` |
| **Debug** | Diagnostic ordonné (Gradle, YAML, NGX, séquences) | `knowledge/playbooks/debugging.md` |
| **Performance** | Optimisation ciblée sans casser la cohérence de versions | `knowledge/playbooks/optimization.md` |
| **Connaissance statique** | Patterns réutilisables (fiches sous `knowledge/`, non liées à un nom de projet imposé) | `knowledge/c8oforms-patterns.md`, `knowledge/lib-extended-ngx-patterns.md`, etc. |
| **Blueprints** | Modèles à injecter (séquences, fragments NGX) plutôt que tout recoder | `blueprints/` |
| **Contrat moteur** | Outils MCP, introspection | `mcp/` |
| **Exécution** | Harness CLI, preuves Gradle | `harness/` |
| **Mémoire évolutive** | Leçons apprises, anti-patterns | `knowledge/memory/` |

## Principe d’auto-apprentissage

1. **Avant** une action risquée : consulter `versions-manifest.yaml`, `reasoning-loop.md`, et une entrée similaire dans `knowledge/memory/LESSONS.md` si elle existe.
2. **Pendant** : produire des **preuves** (sortie `engine doctor`, `load`, logs MCP) plutôt que des suppositions.
3. **Après** : si une erreur ou une décision a un coût de rétention, **ajouter** une entrée datée dans `LESSONS.md` via **`scripts/append-lesson.sh`** (ou `LESSONS_TEMPLATE.md` à la main).
4. **Échec `load`** : le harness peut **croiser** le message d’erreur avec `LESSONS.md` (`C8O_AI_BRAIN` ou `CONVERTIGO_LESSONS_PATH`) et afficher des **pistes** (`engine doctor` expose aussi la présence de la mémoire).

Rien n’est « magique » : la mémoire s’enrichit **volontairement** ; le dépôt fournit la structure et les règles.

```mermaid
flowchart LR
  subgraph method [Méthode]
    O[Observer] --> H[Hypothèse]
    H --> P[Preuve harness / MCP]
    P --> L[LESSONS.md]
  end
  subgraph store [Stockage]
    K[patterns]
    M[mcp]
    HAR[harness]
  end
  L --> K
```

## Rôle de l’Architecte en Chef (IA)

- **Tracer** le périmètre (quels projets **réellement** dans le workspace ou référencés dans `c8oProject.yaml`, quel moteur).
- **Refuser** les mélanges 8.3 / 8.4 non justifiés.
- **Exiger** une validation Gradle (`load` au minimum) avant de valider une itération YAML.
- **Documenter** les écarts au pattern standard (pourquoi ce projet est une exception).

## Point d’entrée pour Cursor / l’IA

1. `templates/.cursorrules` + `templates/GLOBAL_SKILLS.md` (copiés dans le workspace).
2. Ce fichier `SYSTEM.md`.
3. `knowledge/learning/reasoning-loop.md` pour toute tâche non triviale.
4. `blueprints/` pour réutiliser des architectures types (ex. `core-features/generic-crud-fullsync`).
