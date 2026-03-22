#!/usr/bin/env bash
# Capitalisation : ajoute une leçon en tête de knowledge/memory/LESSONS.md
# Usage :
#   export C8O_AI_BRAIN=/chemin/vers/c8o-ai-brain   # optionnel si lancé depuis le clone
#   ./scripts/append-lesson.sh --title "..." --context "..." --solution "..." \
#       [--snippet "$(cat snippet.txt)"]
set -euo pipefail
DIR="$(cd "$(dirname "$0")" && pwd)"
exec python3 "$DIR/append_lesson.py" "$@"
