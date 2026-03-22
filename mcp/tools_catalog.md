# Catalogue des requestables MCP (référence)

Extrait logique du projet **ConvertigoMCP** (`c8oprj-c8o-mcp`). Les noms exacts sont des séquences `↓tools_*` dans `c8oProject.yaml`.

## Infrastructure MCP

- `internal_call`, `internal_call_stub`, `internal_json_schema`, `internal_list_tools_info`, `internal_studio_refresh`
- `mcp_endpoint`, `mcp_error_response`, `mcp_initialize`, `mcp_logging_set_level`, `mcp_ping`
- `mcp_prompts_call`, `mcp_prompts_list`, `mcp_resources_list`, `mcp_resources_read`, `mcp_resources_templates_list`
- `mcp_tools_list`

## Outils (`tools_*`)

| Requestable | Rôle (résumé) |
|-------------|----------------|
| `tools_batch_call` | Appels groupés |
| `tools_crud_proof` | Preuve / validation CRUD |
| `tools_crud_status` | État CRUD |
| `tools_databaseobject_delete` | Suppression d’objet |
| `tools_databaseobject_move` | Déplacement |
| `tools_databaseobject_rename` | Renommage |
| `tools_databaseobject_schema` | Schéma |
| `tools_databaseobject_search` | Recherche |
| `tools_databaseobject_tree_apply` | Application d’arbre |
| `tools_databaseobject_tree_get` | Lecture d’arbre |
| `tools_log_view` | Consultation logs |
| `tools_marketplace_import` | Import marketplace |
| `tools_marketplace_list` | Liste marketplace |
| `tools_mobile_builder_open` | Ouverture Mobile Builder |
| `tools_palette_describe` | Description palette |
| `tools_palette_list` | Liste palette |
| `tools_project_delete` | Suppression projet |
| `tools_project_js_get` | Lecture JS projet |
| `tools_project_js_set` | Écriture JS projet |
| `tools_project_list` | Liste projets chargés |
| `tools_project_list_symbols` | Symboles |
| `tools_project_reload` | Rechargement |
| `tools_project_save` | Sauvegarde |
| `tools_rag_query` | Requête RAG |
| `tools_report_create` | Rapport |
| `tools_requestable_execute` | Exécution requestable |
| `tools_requestable_stub_get` | Stub GET |
| `tools_requestable_stub_set` | Stub SET |
| `tools_upsert_crud` | Upsert CRUD |
| `tools_upsert_ngx_crud_kit` | Kit CRUD NGX |

Pour les détails JSON/XML, ouvrir les YAML correspondants dans `mcp/sequences/` après synchronisation.
