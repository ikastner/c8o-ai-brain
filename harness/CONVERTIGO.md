# Harness Convertigo — notes techniques

## Modèle « fichiers + moteur »

1. **Fichiers** : le projet est décrit par `c8oProject.yaml` et des fragments sous `_c8oProject/`.
2. **Moteur** : `load`, `export`, `car`, etc. passent par le **plugin Gradle** `convertigo` (`com.twinsoft.convertigo.engine.CLI`).

## Gradle minimal dans un POC (template validé)

À la racine du projet Convertigo :

- `settings.gradle` — `pluginManagement` : `mavenLocal()`, `https://m2.convertigo.com`, `mavenCentral()`, `gradlePluginPortal()` ; `dependencyResolutionManagement` avec les mêmes dépôts (sans `m2.convertigo.com`, les dépendances `com.convertigo.*` du moteur ne se résolvent pas).
- `build.gradle` — `plugins { id 'convertigo' version '…' }` (aligner la version sur celle publiée depuis ton clone moteur ou sur [m2.convertigo.com](https://m2.convertigo.com)).
- `gradle.properties` — JVM / encodage si besoin.
- **Wrapper** — copier `gradlew`, `gradlew.bat`, `gradle/wrapper/*` depuis le dépôt moteur ou un projet Studio.

### Première utilisation (publier le plugin en local)

Depuis le clone **`convertigo`**, si tu développes le moteur :

```bash
./gradlew :gradle-plugin:publishToMavenLocal
```

Sans publication locale, Gradle ne trouve pas le plugin `convertigo` (sauf si tu utilises uniquement le dépôt `m2.convertigo.com` pour une version déjà publiée en ligne).

### Correctif moteur (dépôt sans `c8o.m2.url`)

Dans `gradle-plugin/build.gradle`, la compilation du plugin ne doit pas dépendre de `:engine:publish` (publication AWS) ; utiliser `:engine:publishToMavenLocal` à la place. Sinon `publishToMavenLocal` du plugin échoue sans credentials Maven internes.

## Variables d’environnement (harness)

| Variable | Rôle |
|----------|------|
| `CONVERTIGO_PROJECT` | Racine du projet si `--project` est omis |
| `CONVERTIGO_GRADLEW` | Chemin absolu vers un `gradlew` externe ; le CLI ajoute `-p <projet>` |
| `CONVERTIGO_PROJECT_SEARCH_ROOT` | Répertoire de départ pour la recherche de `c8oProject.yaml` (au lieu du répertoire courant) |
| `CONVERTIGO_PROJECT_SEARCH_MAX_DEPTH` | Profondeur max de remontée (défaut : 64) |
| `CONVERTIGO_TEST_PROJECT` | (tests uniquement) projet avec `c8oProject.yaml` pour les tests d’intégration |
| `C8O_AI_BRAIN` | Racine du dépôt **c8o-ai-brain** (mémoire `LESSONS.md`, suggestions après échec `load`) |
| `CONVERTIGO_LESSONS_PATH` | Chemin **explicite** vers `LESSONS.md` (prioritaire sur `C8O_AI_BRAIN`) |
| `CONVERTIGO_ENGINE_ROOT` | Clone du **moteur Convertigo** (répertoire contenant `gradlew`) — utilisé par `engine run --fix -- load` pour exécuter un `./gradlew …` présent dans le champ **Correctif** d’une leçon |

## Mode `--fix` (après échec `load`)

```bash
cli-anything-convertigo --project /chemin/projet engine run --fix -- load
# ou sans confirmation : --yes (attention)
cli-anything-convertigo engine run --fix --yes -- load
```

Si `load` échoue, le harness croise l’erreur avec `LESSONS.md`, affiche les leçons pertinentes, puis **propose** d’exécuter un correctif **Gradle** scriptable (ex. `` `./gradlew :gradle-plugin:publishToMavenLocal` `` dans le **Correctif**) lorsque `CONVERTIGO_ENGINE_ROOT` pointe vers un clone où `gradlew` est présent.

## Audit projet & Doctor

```bash
cli-anything-convertigo --json project audit
cli-anything-convertigo project audit --fix          # propose Private pour SEC001
engine doctor --audit                               # Doctor + rapport SEC001 / SEC002
```

Avec **`engine run --fix -- load`**, un **audit** est d’abord exécuté : si une séquence **Public** avec SQL `UPDATE`/`DELETE` est détectée (SEC001), le harness propose de passer en **`accessibility: Private`** avant les correctifs Gradle issus de la mémoire.

## Tests de séquences (Sequence-Test-Runner)

Fichiers **`_c8oProject/tests/*.test.yaml`** (voir `templates/test-schema.yaml`). Exécution :

```bash
cli-anything-convertigo project test                    # validation + comparaison sur mocks si définis
cli-anything-convertigo project test --execute          # appels HTTP (CONVERTIGO_TEST_BASE_URL, défaut http://127.0.0.1:18080/convertigo)
```

Variable optionnelle : `CONVERTIGO_TEST_URL_PATTERN` pour le chemin d’URL des requestables (défaut `{base}/projects/{project}/sequences/{sequence}`).

## Index de dépendances & renommage sûr

```bash
cli-anything-convertigo project impact MaSequence
cli-anything-convertigo project rename AncienNom NouveauNom
cli-anything-convertigo project rename AncienNom NouveauNom --dry-run
```

`impact` liste les fichiers YAML / TS / HTML qui référencent le symbole (heuristiques). `rename` applique des substitutions ciblées, renomme éventuellement `_c8oProject/sequences/{ancien}.yaml`, puis lance **`project test`** par défaut (`--no-test` pour désactiver).

## CI/CD (GitHub Actions)

Composite Action réutilisable : **`.github/actions/convertigo-ci`** — installe le harness, écrit `audit.json`, exécute Gradle (`load` par défaut), génère des release notes (audit + historique Git). Voir **`.github/actions/convertigo-ci/README.md`**.

## Alignement de version

La ligne `↑convertigo:` dans `c8oProject.yaml` doit rester cohérente avec la version du moteur utilisée pour `load` / `export`, le plugin Gradle, et les templates NGX (`mobilebuilder_tpl_8_3_*` vs `8_4_*`). Voir `../templates/versions-manifest.yaml` dans **c8o-ai-brain**.
