# Leçons apprises (mémoire vivante)

Ajouter les entrées **en tête du fichier** (plus récent en premier). Utiliser `LESSONS_TEMPLATE.md` comme guide.

---

## 2025-03-22 — Renommer une brique de base sans effet domino

- **Contexte** : Refactor d’une séquence / connecteur / bean NGX référencé à plusieurs endroits (`sequenceName`, `.call("…")`, clés `↓Nom`, feuilles `🗏 sequences/…`).
- **Symptôme** : renommage manuel partiel → `load` OK mais runtime cassé (mauvais requestable, TS obsolète).
- **Cause racine** : absence de vue d’ensemble des **dépendances** et remplacements au **grep** trop larges ou oubli de fichiers.
- **Correctif** : utiliser **`cli-anything-convertigo project impact <Symbole>`** pour lister les fichiers, puis **`project rename <ancien> <nouveau>`** (remplacements ciblés + renommage optionnel de `_c8oProject/sequences/{ancien}.yaml`) et **`project test`** en fin de chaîne. Vérifier les patterns non couverts (JS dynamique, chaînes construites en runtime).
- **Prévention** : branche Git ou sauvegarde avant rename ; en CI, enchaîner audit + tests après merge.
- **Liens** : `harness/cli_anything/convertigo/core/indexer.py`

## 2025-03-22 — Sequence-Test-Runner : structurer un test FullSync vs SQL

- **Contexte** : Fichiers `*.test.yaml` sous `_c8oProject/tests/` ; commande `cli-anything-convertigo project test` (voir `templates/test-schema.yaml`).
- **Séquence SQL (lecture / recherche)** : `input` = variables transaction alignées sur les `:param` / `queryParameters` du `SQLConnector` ; `expected` cible surtout un **document JSON stable** produit en fin de séquence (ex. `{ rows: [...], count: N }`). Les assertions portent souvent sur `len(result.get('rows',[]))` ou des champs scalaires.
- **Séquence FullSync / réplication** : la sortie inclut souvent **état de sync**, **curseurs**, **filtres** ou IDs de documents — peu reproductibles sans jeu de données fixe. Préférer : **mock** (`meta.mock_response_file`) pour la CI sans moteur, ou un **bac à sable** avec données seed ; en HTTP réel, fixer `input` (ex. `since`, `batchSize`) et n’assert que des **invariants** (`status`, présence de clés, `len >= 0`), pas des UUID aléatoires.
- **Prévention** : pour toute nouvelle séquence métier, ajouter un `.test.yaml` minimal (smoke) avant merge ; `project test` en mode défaut valide le schéma + mock sans serveur.
- **Liens** : `harness/cli_anything/convertigo/core/tester.py`, `templates/test-schema.yaml`

## 2025-03-22 — Ne jamais exposer une séquence de suppression en Public

- **Contexte** : Audit sécurité `project audit` / règle SEC001 sur les séquences `_c8oProject/sequences/*.yaml`.
- **Symptôme** : Séquence `accessibility: Public` avec `DELETE` / `UPDATE` SQL — appelable sans garde-fou d’authentification côté moteur.
- **Cause racine** : Confusion entre « exposer une API » et « rendre la séquence requestable sans contrôle ».
- **Correctif** : Passer la séquence en `accessibility: Private` et ajouter un **contrôle de rôle** (step explicite ou séquence enveloppe) avant les steps SQL sensibles.
- **Prévention** : Lancer `cli-anything-convertigo --json project audit` en CI ; utiliser `engine run --fix -- load` pour proposer le passage en Private si SEC001 détecté.
- **Liens** : `harness/cli_anything/convertigo/core/audit.py`
- **Snippet** :

```yaml
# Avant (à risque)
accessibility: Public
↓Danger [steps.SQLConnector-1]:
  query: |
    DELETE FROM audit_log WHERE id = :id

# Après — Private + contrôle (noms de beans à valider dans Studio)
accessibility: Private
↓CheckRole [steps.SimpleStep-check]:
  expression: |
    '/* TODO: vérifier session / rôle admin avant toute mutation */'
↓Danger [steps.SQLConnector-1]:
  query: |
    DELETE FROM audit_log WHERE id = :id
```

## 2025-03-22 — Blueprint Global Search — debounce NGX / Convertigo

- **Contexte** : Création du blueprint `blueprints/complex-features/global-search` (recherche multi-sources, Ionic NGX, template 8.4).
- **Symptôme** : Risque de saturer le réseau et le moteur si chaque frappe déclenche un `CallSequenceAction`.
- **Cause racine** : Absence de fenêtre temporelle (debounce) entre la saisie utilisateur et l’appel séquence.
- **Correctif** : Dans le code TypeScript généré (Mobile Builder), chaîner `ionInput` / `valueChanges` avec `debounceTime(300–400)` et `distinctUntilChanged` avant d’appeler la séquence `global_search`. Côté YAML, documenter `debounceMs` et ne pas lier la séquence directement au keypress brut.
- **Prévention** : Toujours prévoir un état `loading` + skeleton ; valider avec le harness après modification.
- **Liens** : `blueprints/complex-features/global-search/README.md`
- **Snippet** :

```typescript
// Exemple Angular (page générée)
this.searchControl.valueChanges.pipe(
  debounceTime(350),
  distinctUntilChanged()
).subscribe(q => this.runGlobalSearch(q));
```

## 2025-03-22 — Plugin Convertigo introuvable (Gradle)

- **Contexte** : Premier `load` sur un POC après clone moteur ; plugin `convertigo` non résolu depuis Maven local.
- **Symptôme** : Erreur Gradle « plugin convertigo not found » ou résolution impossible.
- **Cause racine** : Plugin non publié dans le dépôt local (`~/.m2`).
- **Correctif** : Depuis le clone du moteur Convertigo : `./gradlew :gradle-plugin:publishToMavenLocal`
- **Prévention** : Documenter la version du plugin dans `build.gradle` et l’aligner sur `↑convertigo`.
- **Liens** : `harness/CONVERTIGO.md`
