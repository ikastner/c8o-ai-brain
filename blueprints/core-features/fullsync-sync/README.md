# Blueprint **Offline-First Data** (FullSync + PouchDB)

Architecture **FullSync** avec filtres de réplication, **statut en ligne/hors ligne** et **IonList** sur données locales (PouchDB / CouchDB selon ton déploiement).

## Fichiers

| Fichier | Rôle |
|---------|------|
| `sequence-replication-filters.yaml` | Séquences : pull/push, filtres de réplication (query / sélecteur). |
| `ngx-sync-status-and-list.yaml` | Bandeau connectivité + liste branchée sur la source locale. |

## Backend

- Remplacer les noms de **FullSyncSource**, **TransactionVariable**, connecteurs.
- Les **filtres** (dossiers CouchDB, vues, ou critères métier) doivent être alignés avec la politique de confidentialité (ne pas répliquer plus de données que nécessaire).

## Frontend

- **PouchDB** : souvent exposé via `cordova-plugin-sqlite` / adaptateur ; le binding NGX utilise des variables page (`script:this.localRows`) alimentées après `sync` / `changes`.
- **On/Off line** : `navigator.onLine` + événements `online` / `offline` (listener dans le TS généré ou handler NGX).
- **IonList** : `UIDynamicIterate` sur la collection locale ; rafraîchir après `sync`.

## Validation

`project audit` → `engine run -- load` → Mobile Builder.
