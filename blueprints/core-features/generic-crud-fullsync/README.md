# Blueprint `generic-crud-fullsync`

Objectif : esquisse **FullSync + liste Ionic** pour applications NGX **8.4** (template `mobilebuilder_tpl_8_4_0_ngx` ou équivalent aligné sur `↑convertigo`).

## Contenu

| Fichier | Rôle |
|---------|------|
| `sequence-fullsync.yaml` | Squelette de séquence : initialisation source FullSync, branchement CRUD (à compléter). |
| `ngx-ionlist-fragment.yaml` | Fragment de page NGX : `ion-list` / `ion-item` avec itération dynamique. |

## Intégration

1. Copier la séquence sous `_c8oProject/sequences/` de ton projet (nom unique).
2. Déclarer le requestable dans le projet (Studio ou édition YAML cohérente).
3. Coller le fragment NGX dans une page ou un composant partagé ; ajuster les **QName**, `iterator`, `CallSequenceAction`.
4. `engine run -- load` puis génération Mobile Builder.

## Notes 8.4

- Vérifier beans et propriétés avec ton moteur cible (noms d’attributs pouvant varier selon la branche).
- Ne pas mélanger avec un template **8.3** sans migration.
