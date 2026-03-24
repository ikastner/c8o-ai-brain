<h1 align="center">🧠 c8o-ai-brain</h1>

<p align="center">
  <strong>Le premier cerveau IA portable pour Convertigo<br>
  Méthode · Sécurité · Tests · Vitesse — du snippet au système expert</strong>
</p>

<p align="center">
  <a href="#demarrage-rapide"><img src="https://img.shields.io/badge/Démarrage_rapide-3_cmd-blue?style=for-the-badge" alt="Quick Start"></a>
  <a href="#architecture-du-cerveau"><img src="https://img.shields.io/badge/Architecture-Mermaid-8A2BE2?style=for-the-badge" alt="Architecture"></a>
  <a href="#reference-cli"><img src="https://img.shields.io/badge/CLI-Glossaire-22c55e?style=for-the-badge" alt="CLI"></a>
  <a href="SYSTEM.md"><img src="https://img.shields.io/badge/SYSTEM.md-Expert-64748b?style=for-the-badge" alt="SYSTEM"></a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/python-≥3.10-blue?logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/Convertigo-8.3%20%2F%208.4-orange" alt="Convertigo">
  <img src="https://img.shields.io/badge/cli-Click-00ADD8" alt="Click">
  <img src="https://img.shields.io/badge/sortie-JSON_%2B_humain-blueviolet" alt="Output">
  <img src="https://img.shields.io/badge/harness-cli--anything--convertigo-181717?logo=github" alt="Harness">
</p>

**Une ligne** : clone le dépôt à côté de tes projets, installe le harness, et tu donnes à Cursor / Claude / tout agent une **méthode** (OODA), une **mémoire** (`LESSONS.md`), des **preuves** (`engine run -- load`, `project audit`), et des **outils** (tests de séquences, impact, rename, CI). **Pas** un remplacement de Studio — un **copilote architecte** versionné.

**Lecture complémentaire** : [`SYSTEM.md`](SYSTEM.md) · [`harness/CONVERTIGO.md`](harness/CONVERTIGO.md) · [`templates/GLOBAL_SKILLS.md`](templates/GLOBAL_SKILLS.md) (pour les agents)

---

## 📂 Contenu du dépôt

```
c8o-ai-brain/
├── harness/                              → CLI Python (cli-anything-convertigo)
│   └── cli_anything/convertigo/          → Modules core : audit, tests, indexer, engine, memory…
│       └── tests/                        → Tests unitaires pytest
│
├── knowledge/                      → Base de connaissances Convertigo
│   ├── learning/reasoning-loop.md  → Boucle OODA (méthode de raisonnement)
│   ├── memory/LESSONS.md           → Mémoire vivante (leçons apprises)
│   └── playbooks/                  → Guides : design, debug, optimisation
│
├── blueprints/                     → Modèles YAML/NGX prêts à adapter
│   ├── core-features/              → CRUD, FullSync, listes Ionic
│   └── complex-features/           → Recherche globale, debounce…
│
├── templates/                      → Fichiers de configuration & référence
│   ├── .cursorrules                → Prompt système pour Cursor / Claude
│   ├── GLOBAL_SKILLS.md            → Guide de compétences pour agents IA
│   ├── versions-manifest.yaml      → Correspondance versions Convertigo / NGX (8.3 / 8.4)
│   └── test-schema.yaml            → Schéma YAML pour les tests de séquences
│
├── scripts/                        → Scripts d'installation et d'automatisation
│   ├── setup.sh                    → Bootstrap de l'environnement
│   ├── append-lesson.sh            → Ajout d'une leçon dans LESSONS.md
│   └── sync-mcp-from.sh            → Synchronisation référence MCP
│
├── mcp/                            → Référence MCP (optionnel)
├── .github/actions/convertigo-ci/  → Action GitHub composite (CI/CD)
├── README.md                       → Ce fichier
└── SYSTEM.md                       → Guide architecture système expert
```

| Dossier / Fichier | Ce que c'est |
|---|---|
| **`harness/`** | Le seul package Python à installer — donne la commande `cli-anything-convertigo` |
| **`knowledge/`** | Méthode OODA, mémoire des erreurs passées, guides de débogage et d'optimisation |
| **`blueprints/`** | Recettes YAML/NGX copiables directement dans un projet Convertigo |
| **`templates/`** | Configs pour aligner l'IA (Cursor/Claude) et références de version |
| **`scripts/`** | Automatisation : bootstrap, ajout de leçons, sync MCP |
| **`.github/`** | CI/CD prêt à l'emploi via GitHub Actions |

---

## 📰 Nouveautés

<details open>
<summary><strong>Dernières évolutions (à garder à jour dans ton fork)</strong></summary>

- **Harness** : `project audit` (SEC001/SEC002), `project test` (Sequence-Test-Runner), `project impact` / `project rename` (index de dépendances), `engine` Gradle.
- **CI** : action composite [`.github/actions/convertigo-ci`](.github/actions/convertigo-ci/README.md) (audit, tests, `load`, release notes).
- **Templates** : `templates/test-schema.yaml`, `.cursorrules`, `GLOBAL_SKILLS.md` alignés sur la cartographie du dépôt.

</details>

---

## 🤔 Pourquoi un « cerveau » pour Convertigo ?

Les agents IA raisonnent bien mais **perdent le fil** sur les projets low-code (YAML/XML, NGX, Gradle, versions moteur). **c8o-ai-brain** fixe le cadre :

| Besoin | Ce que le cerveau apporte |
|--------|---------------------------|
| **Méthode** | Boucle **OODA** documentée dans [`knowledge/learning/reasoning-loop.md`](knowledge/learning/reasoning-loop.md) — pas de « ça devrait marcher » sans preuve. |
| **Sécurité** | **`project audit`** — séquences Public + SQL destructeur (SEC001), HttpConnector URI statique (SEC002). |
| **Tests** | **`_c8oProject/tests/*.test.yaml`** — schéma [`templates/test-schema.yaml`](templates/test-schema.yaml), mocks ou HTTP. |
| **Vitesse** | **Blueprints** (`blueprints/`) + **index** (`project impact` / `rename`) pour éviter l’effet domino. |
| **Mémoire** | **`knowledge/memory/LESSONS.md`** — le harness peut suggérer des leçons après un échec `load`. |

---

<a id="demarrage-rapide"></a>

## 🚀 Démarrage rapide

### Prérequis

- **Python 3.10+**
- Un **projet Convertigo** avec `c8oProject.yaml` (voisin du clone ou chemin explicite)
- Gradle : `gradlew` dans le projet ou **`CONVERTIGO_GRADLEW`** vers un wrapper du moteur
- Optionnel : **Cursor** (ou autre IDE) — copie de `templates/.cursorrules` et `templates/GLOBAL_SKILLS.md`

### Les 3 commandes « magiques »

À la racine du clone :

```bash
chmod +x scripts/setup.sh && ./scripts/setup.sh
```

Puis charge l’environnement généré (le script affiche le chemin) :

```bash
source .env.c8o-brain.generated
```

Installe le CLI :

```bash
cd harness && pip install -e .
```

Tu obtiens **`cli-anything-convertigo`**. Définis **`CONVERTIGO_PROJECT`** vers la racine du projet Convertigo, ou passe **`--project /chemin`** à chaque invocation.

### Première preuve sur un projet

```bash
cd /chemin/vers/ton_projet_convertigo
cli-anything-convertigo --json project info
cli-anything-convertigo project audit
cli-anything-convertigo engine run -- load
```

<details>
<summary><strong>Optionnel — Cursor / agent</strong></summary>

Copie dans ton workspace de code :

- `templates/.cursorrules` → règles « Architecte en Chef »
- `templates/GLOBAL_SKILLS.md` → guide agent (commandes, dossiers, OODA)

</details>

---

## 💡 Vision : du snippet au système expert

- **Portable** — même dépôt, plusieurs projets : `CONVERTIGO_PROJECT` ou `--project`.
- **Agent-native** — **`--json`** sur audit, tests, doctor, pour consommation automatique.
- **Aligné versions** — [`templates/versions-manifest.yaml`](templates/versions-manifest.yaml) : ne pas mélanger 8.3 / 8.4 sans migration.

---

## 🎯 Quand utiliser c8o-ai-brain ?

<table>
<tr>
<td width="33%">

### 🏗️ Concevoir une feature

Playbooks [`knowledge/playbooks/`](knowledge/playbooks/), blueprints [`blueprints/`](blueprints/), puis `engine run -- load` pour valider.

</td>
<td width="33%">

### 🛡️ Sécuriser & tester

`project audit` en CI ; `project test` avec mocks ou moteur joignable ; `convertigo-ci` pour tout enchaîner.

</td>
<td width="33%">

### 🔁 Refactorer sans casser

`project impact` puis `project rename` ; la mémoire dans `LESSONS.md` pour les pièges récurrents.

</td>
</tr>
</table>

---

## ✨ Comment ça marche (les piliers)

<table>
<tr>
<td width="50%">

### 🔁 Boucle OODA + preuve

Observer le projet → hypothèse → **Gradle `load`**, audit, tests — pas de validation « au feeling ».

</td>
<td width="50%">

### 🧪 Tests de séquences décrits en YAML

Fichiers `*.test.yaml` sous `_c8oProject/tests/` ; comparaison `expected` + assertions optionnelles.

</td>
</tr>
<tr>
<td width="50%">

### 🔍 Index & rename

Scan YAML + TS/HTML mobiles pour dépendances ; `rename` met à jour les références puis lance `project test` par défaut.

</td>
<td width="50%">

### 📦 Harness unique

Un paquet **`cli-anything-convertigo`** : `project`, `fs`, `engine`, `repl` — voir [`harness/setup.py`](harness/setup.py).

</td>
</tr>
</table>

### Douleur → réponse (résumé)

| Friction | Réponse c8o-ai-brain |
|----------|----------------------|
| « L’IA invente des noms de projet » | Lire **`c8oProject.yaml`** ; `project info` ; `GLOBAL_SKILLS` impose le périmètre réel. |
| « Public + SQL dangereux » | **`project audit`** SEC001 ; `--fix` propose `Private`. |
| « Renommage = régression » | **`project impact`** + **`project rename`** + tests. |
| « Load échoue toujours pareil » | **`LESSONS.md`** + suggestions harness ; `engine run --fix -- load`. |

---

<a id="architecture-du-cerveau"></a>

## 🏗️ Architecture du cerveau

> **Affichage** : sur **GitHub.com** (onglet du dépôt), le bloc ci-dessous est rendu comme un graphique. Dans **Cursor / VS Code**, l’aperçu Markdown affiche souvent le code Mermaid tel quel — c’est normal ; installe une extension « Mermaid » ou ouvre le fichier sur GitHub.

```mermaid
flowchart TB
  subgraph brain["c8o-ai-brain"]
    H["Harness + cli-anything-convertigo"]
    M["knowledge/memory + LESSONS.md"]
    K["knowledge + playbooks"]
    B["blueprints YAML/NGX"]
    T["templates + Cursor"]
  end
  subgraph proj["Projet Convertigo"]
    P["c8oProject.yaml"]
    Y["_c8oProject/"]
    G["Gradle / Studio"]
  end
  H -->|"project, fs, engine"| P
  H -->|"si échec load"| M
  K -->|"OODA, debug"| H
  B -->|"copier / adapter"| Y
  T -->|"versions 8.3/8.4"| H
  H -->|"load, doctor"| G
  M -->|"append-lesson"| M
```

**Cartographie canonique**

| Dossier | Rôle |
|---------|------|
| **`harness/`** | Package **cli-anything-convertigo** |
| **`knowledge/`** | Méthode, `learning/`, `playbooks/`, patterns |
| **`knowledge/memory/`** | **`LESSONS.md`** (vivant) |
| **`blueprints/`** | Modèles `core-features/`, `complex-features/` |
| **`templates/`** | `versions-manifest.yaml`, `test-schema.yaml`, `.cursorrules`, `GLOBAL_SKILLS.md` |
| **`scripts/`** | `setup.sh`, `append-lesson.sh`, `sync-mcp-from.sh` |
| **`mcp/`** | Référence MCP |
| **`.github/`** | Action **convertigo-ci** |

---

<a id="reference-cli"></a>

## 📖 Référence CLI — `cli-anything-convertigo`

Options globales : **`--json`**, **`--project <racine>`** (sinon `CONVERTIGO_PROJECT` ou découverte de `c8oProject.yaml`).

| Commande | Description |
|----------|-------------|
| **`project info`** | Moteur déclaré, nom de projet, fichiers sous `_c8oProject` |
| **`project paths`** | Chemins clés (`c8oProject.yaml`, Ionic, DisplayObjects, …) |
| **`project audit`** | SEC001 / SEC002 ; `--fix` / `--yes` |
| **`project test`** | `*.test.yaml` ; `--execute` (HTTP) |
| **`project impact <symbole>`** | Fichiers qui référencent le symbole |
| **`project rename <a> <b>`** | Renommage + `project test` (sauf `--no-test`, `--dry-run`, …) |
| **`fs read` / `write` / `list`** | Fichiers projet (sandbox) |
| **`engine doctor`** | Gradle, mémoire ; `--audit` |
| **`engine tasks`** | Tâches Gradle documentées |
| **`engine run -- …`** | ex. `load`, `export` ; `--fix` après échec |
| **`repl`** | REPL interactif |

Détails : **`harness/CONVERTIGO.md`**.

---

## 🎬 Premier pas : page « sécurisée » en 2 minutes

1. Vérifie **`↑convertigo`** et le template NGX dans **`templates/versions-manifest.yaml`**.
2. Séquence sensible : **`accessibility: Private`** + contrôle rôle / session si besoin.
3. Machine : `project audit` puis `engine run -- load`.
4. Front : `CallSequenceAction` cohérent ; debounce si recherche (voir blueprint **global-search**).
5. Optionnel : `_c8oProject/tests/*.test.yaml` + `project test`.

---

## 🧪 Tests développeur (harness)

```bash
cd harness
python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
python -m pytest cli_anything/convertigo/tests/ -v
```

---

## 🔄 CI — GitHub Actions

Voir [`.github/actions/convertigo-ci/README.md`](.github/actions/convertigo-ci/README.md) : audit, `project test`, Gradle `load`, release notes.

---

## 🔌 MCP complet (optionnel)

```bash
export C8O_MCP_SOURCE=/chemin/vers/c8oprj-c8o-mcp
./scripts/sync-mcp-from.sh
```

---

## 📦 Initialiser un dépôt Git

```bash
git init && git add . && git commit -m "Import c8o-ai-brain"
git branch -M main
git remote add origin <url>
git push -u origin main
```

---

<p align="center">
  <strong>c8o-ai-brain</strong> — raisonner sur Convertigo avec des preuves, pas seulement du texte.<br>
  <em>La mémoire vive reste <code>knowledge/memory/LESSONS.md</code>.</em>
</p>
