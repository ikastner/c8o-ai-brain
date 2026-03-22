#!/usr/bin/env bash
# Copie js/ et sequences (outils) depuis un clone de c8oprj-c8o-mcp vers c8o-ai-brain/mcp/
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
SRC="${C8O_MCP_SOURCE:-}"

if [[ -z "$SRC" ]]; then
  echo "Définis C8O_MCP_SOURCE=/chemin/vers/c8oprj-c8o-mcp" >&2
  exit 1
fi

if [[ ! -f "$SRC/c8oProject.yaml" ]]; then
  echo "Chemin invalide: $SRC (c8oProject.yaml manquant)" >&2
  exit 1
fi

mkdir -p "$ROOT/mcp/sequences"
rsync -a --delete "$SRC/js/" "$ROOT/mcp/js/"
cp "$SRC/c8oProject.yaml" "$ROOT/mcp/c8oProject-reference.yaml"

shopt -s nullglob
for f in "$SRC/_c8oProject/sequences"/tools_*.yaml; do
  cp "$f" "$ROOT/mcp/sequences/"
done
for name in mcp_endpoint.yaml mcp_initialize.yaml mcp_tools_list.yaml mcp_error_response.yaml mcp_ping.yaml \
  internal_list_tools_info.yaml tools_batch_call.yaml; do
  if [[ -f "$SRC/_c8oProject/sequences/$name" ]]; then
    cp "$SRC/_c8oProject/sequences/$name" "$ROOT/mcp/sequences/"
  fi
done

echo "OK — MCP synchronisé depuis $SRC"
