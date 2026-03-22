# MCP Convertigo — définitions d’outils (c8oprj-c8o-mcp)

Ce dossier contient une **référence** alignée sur le dépôt **`c8oprj-c8o-mcp`** (projet Mashup Sequencer exposant des séquences `tools_*` pour agents / MCP).

## Contenu attendu

Après clonage ou copie depuis ton monorepo :

- **`js/`** — scripts inclus par les séquences (`include("js/...")`).
- **`sequences/`** — YAML `tools_*.yaml`, `mcp_*.yaml`, `internal_list_tools_info.yaml`, etc.
- **`c8oProject-reference.yaml`** — extrait du `c8oProject.yaml` amont (liste des requestables outils).

Si ces dossiers sont **vides** dans ton dépôt distant, exécute depuis la racine de **c8o-ai-brain** :

```bash
export C8O_MCP_SOURCE=/chemin/vers/c8oprj-c8o-mcp
./scripts/sync-mcp-from.sh
```

## Catalogue des outils (aperçu)

Les requestables suivent le préfixe `tools_` :

- `tools_project_list`, `tools_project_save`, `tools_project_reload`, `tools_project_delete`
- `tools_project_js_get`, `tools_project_js_set`, `tools_project_list_symbols`
- `tools_databaseobject_tree_get`, `tools_databaseobject_tree_apply`, `tools_databaseobject_search`, `tools_databaseobject_schema`, `tools_databaseobject_delete`, `tools_databaseobject_move`, `tools_databaseobject_rename`
- `tools_requestable_execute`, `tools_requestable_stub_get`, `tools_requestable_stub_set`
- `tools_mobile_builder_open`
- `tools_palette_list`, `tools_palette_describe`
- `tools_marketplace_list`, `tools_marketplace_import`
- `tools_log_view`
- `tools_upsert_crud`, `tools_upsert_ngx_crud_kit`, `tools_crud_proof`, `tools_crud_status`
- `tools_batch_call`, `tools_rag_query`, `tools_report_create`

Point d’entrée MCP côté séquence : `mcp_endpoint`, `mcp_tools_list`, `mcp_initialize`, etc.

Voir le fichier **`tools_catalog.md`** pour la liste complète extraite du `c8oProject` de référence.

## Source amont

- Dépôt : **c8oprj-c8o-mcp** (Convertigo).
- Ne pas modifier ce dossier à la légère : c’est **un miroir** pour le cerveau IA ; la version « canonique » reste le dépôt MCP.
