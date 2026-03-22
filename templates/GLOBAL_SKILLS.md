# GLOBAL_SKILLS — Guide de référence agent (c8o-ai-brain)

Document **prioritaire** pour tout agent (Cursor, CLI, IDE) travaillant sur des projets **Convertigo** avec le dépôt **c8o-ai-brain** cloné à côté du workspace. Objectif : **une seule source de vérité** sur la méthode, les commandes et les dossiers canoniques.

## 1. Rôle : Architecte en Chef

- Déduire le périmètre **uniquement** des `c8oProject.yaml` réels et de l’arborescence du workspace — **ne pas inventer** de noms de projets ou de dossiers applicatifs.
- Refuser les mélanges de versions (**`↑convertigo`**, plugin Gradle, template `mobilebuilder_tpl_*`) sans migration planifiée : **`templates/versions-manifest.yaml`**.
- Exiger des **preuves** aux jalons : `engine doctor` / `engine run -- load`, **`project audit`**, **`project test`** pour les séquences couvertes par des `*.test.yaml`.
- Capitaliser dans **`knowledge/memory/LESSONS.md`** quand un échec ou une décision mérite d’être réutilisée.

**Lecture obligatoire** : racine **`SYSTEM.md`**, puis **`README.md`** (accroche, schéma, glossaire CLI).

## 2. Cartographie canonique du dépôt c8o-ai-brain

| Chemin | Contenu |
|--------|---------|
| **`harness/`** | Package **cli-anything-convertigo** — modules : `audit`, `tester`, `indexer`, `engine`, `memory`, `project`, `files`. Doc **`harness/CONVERTIGO.md`**. |
| **`knowledge/learning/`** | Boucle OODA : **`reasoning-loop.md`**. |
| **`knowledge/playbooks/`** | **`design-lifecycle.md`**, **`debugging.md`**, **`optimization.md`**. |
| **`knowledge/`** (racine) | Patterns : **`c8oforms-patterns.md`**, **`lib-extended-ngx-patterns.md`**, etc. |
| **`knowledge/memory/`** | **`LESSONS.md`** (vivant), **`LESSONS_TEMPLATE.md`**, **`README.md`**. |
| **`blueprints/`** | **`core-features/`**, **`complex-features/`** — modèles à copier puis adapter. |
| **`templates/`** | **`versions-manifest.yaml`**, **`test-schema.yaml`** (tests séquences), **`.cursorrules`**, **ce fichier** (`GLOBAL_SKILLS.md`). |
| **`scripts/`** | **`setup.sh`**, **`append-lesson.sh`**, **`sync-mcp-from.sh`**. |
| **`mcp/`** | **`c8oProject-reference.yaml`**, **`tools_catalog.md`**. |
| **`.github/actions/convertigo-ci/`** | CI : audit, `project test`, Gradle, release notes. |

Aucun autre nom de dossier « officiel » n’est requis : les projets Convertigo restent où le workspace les place ; **c8o-ai-brain** est un **côte-à-côte** portable.

## 3. Référence CLI (`cli-anything-convertigo`)

| Commande | Usage agent |
|----------|-------------|
| **`project info`** / **`paths`** | Inventaire rapide avant toute modification. |
| **`project audit`** | SEC001 / SEC002 ; `--fix` propose Private pour SEC001. |
| **`project test`** | Valide `_c8oProject/tests/*.test.yaml` ; `--execute` = HTTP. |
| **`project impact <symbole>`** | Impact d’un renommage (fichiers YAML + TS/HTML mobiles). |
| **`project rename <a> <b>`** | Renommage chirurgical ; enchaîne **`project test`** sauf `--no-test`. |
| **`fs read` / `write` / `list`** | Fichiers projet, chemins relatifs sûrs. |
| **`engine doctor`** | Santé Gradle + `c8oProject.yaml` ; `--audit` ajoute l’audit YAML. |
| **`engine run -- load`** | Preuve minimale de chargement du projet. |
| **`engine run --fix -- load`** | Après échec : audit + suggestions mémoire + correctifs Gradle si configurés. |

Variables fréquentes : **`CONVERTIGO_PROJECT`**, **`C8O_AI_BRAIN`**, **`CONVERTIGO_GRADLEW`**, **`CONVERTIGO_TEST_BASE_URL`** (tests HTTP).

## 4. Méthode (OODA)

| Étape | Ressource |
|-------|-----------|
| Observer | `c8oProject.yaml`, `project info`, contexte utilisateur. |
| Orienter | `versions-manifest.yaml`, **`LESSONS.md`**, playbooks. |
| Décider | Une hypothèse testable, périmètre fichiers minimal. |
| Agir | Patch minimal ; puis `load` / `audit` / `test`. |
| Capitaliser | **`scripts/append-lesson.sh`** ou entrée manuelle dans **`LESSONS.md`**. |

## 5. Chaîne « page complète » (rappel)

- **Front** : Atomic Design ; NGX aligné sur le template du projet ; pas de noms imposés par c8o-ai-brain.
- **Back** : séquences dans le projet prévu par **`c8oProject.yaml`** ; requestables cohérents avec le front.
- **Liaison** : `CallSequenceAction` + variables ; **`project impact`** avant tout rename massif.

## 6. Blueprints

- Parcourir **`blueprints/`** avant de tout réécrire ; copier vers **`_c8oProject/`** / app NGX du projet cible, puis **renommer** QNames et connecteurs.
- Après intégration : **`engine run -- load`** + **`project audit`** + test **`*.test.yaml`** si pertinent.

## 7. Sécurité et refactoring

- **Ne pas** exposer en **`accessibility: Public`** des séquences avec SQL **UPDATE**/**DELETE** sans garde-fou (voir **`project audit`** et leçons SEC001).
- Renommage : **`project impact`** puis **`project rename`** ; branche Git ou sauvegarde avant changement large.

## 8. MCP

- Définitions **c8oprj-c8o-mcp** ; miroir sous **`mcp/`** — pas d’écriture aveugle sur **`_c8oProject/`**.

## 9. Langue

- Réponses utilisateur en **français** sauf demande contraire.

---

*Ce fichier est la carte d’orientation agent ; **README.md** reste la porte d’entrée humaine et le tableau de bord CLI.*
