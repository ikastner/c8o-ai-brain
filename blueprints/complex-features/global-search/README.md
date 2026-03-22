# Blueprint **Global Search** (multi-sources)

Recherche unifiée : **SQL + REST** côté séquence, barre de recherche NGX avec **debounce**, **skeleton**, **highlight** — patterns alignés sur une **librairie de composants étendus NGX** (grilles / listes documentées), sans nom de projet imposé.

## Fichiers

| Fichier | Rôle |
|---------|------|
| `sequence-global-search.yaml` | Orchestration : entrée `query`, appels connecteur SQL + HTTP (fusion des résultats). |
| `ngx-global-search-panel.yaml` | Panneau : `ion-searchbar`, états chargement / résultats, hooks debounce & highlight. |

## Backend

- Remplacer `YOUR_SQL_CONNECTOR`, `YOUR_REST_CONNECTOR` par les noms réels dans ton projet.
- **Parallèle** : deux branches `TransactionStep` / appels requestable ; fusion JSON dans un `SimpleStep` (adapter selon les steps disponibles sur ton moteur). Si le moteur expose un **ParallelStep**, l’utiliser à la place.

## Frontend (8.4)

- **Debounce** : éviter un `CallSequenceAction` à chaque frappe — utiliser un **délai** côté page (Angular `debounceTime` dans le code TS généré / handler) ou un événement `input` avec throttle documenté dans Studio. Le YAML référence `debounceMs` sur le composant page.
- **Skeleton** : `ion-skeleton-text` pendant `loading===true`.
- **Highlight** : entourer les correspondances (span / `innerHTML` sécurisé selon ta politique) — pattern type **lib extended** (listes / cellules custom).

## Validation

`engine run -- load` puis génération Mobile Builder.

## Tests fonctionnels (Sequence-Test-Runner)

Exemple prêt à copier dans ton projet : `examples/global-search.test.yaml` et `examples/fixtures/global-search-mock-response.json` → placer sous `_c8oProject/tests/` (et `fixtures/` au même niveau que le fichier `.test.yaml`). Puis :

```bash
cli-anything-convertigo project test
```

Schéma des fichiers de test : `templates/test-schema.yaml` (dépôt c8o-ai-brain).
