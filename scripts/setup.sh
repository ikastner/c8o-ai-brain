#!/usr/bin/env bash
# Configure l’environnement « cerveau » pour les projets Convertigo voisins du workspace.
# Usage : depuis le dossier parent de tes projets, ou après avoir défini C8O_WORKSPACE_ROOT.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
BRAIN="$(cd "$SCRIPT_DIR/.." && pwd)"
PARENT="$(cd "$BRAIN/.." && pwd)"

ROOT="${C8O_WORKSPACE_ROOT:-$PARENT}"

echo "c8o-ai-brain: $BRAIN"
echo "Recherche de projets Convertigo sous: $ROOT"

PROJECTS=()
while IFS= read -r f; do
  PROJECTS+=("$(cd "$(dirname "$f")" && pwd)")
done < <(find "$ROOT" -maxdepth 4 -name c8oProject.yaml 2>/dev/null | sort -u)

if [[ ${#PROJECTS[@]} -eq 0 ]]; then
  echo "Aucun c8oProject.yaml trouvé (maxdepth 4). Tu peux fixer CONVERTIGO_PROJECT à la main."
else
  echo "Projets détectés :"
  printf '  %s\n' "${PROJECTS[@]}"
  FIRST="${PROJECTS[0]}"
  echo ""
  echo "Export suggéré (à ajouter à ton ~/.zshrc ou au script d’entrée du workspace) :"
  echo "  export C8O_AI_BRAIN=\"$BRAIN\""
  echo "  export CONVERTIGO_PROJECT=\"$FIRST\""
  echo "  export CONVERTIGO_PROJECT_SEARCH_ROOT=\"$ROOT\""
  echo "  # Si le projet n’a pas de gradlew : chemin vers le wrapper du clone moteur"
  echo "  # export CONVERTIGO_GRADLEW=\"/chemin/vers/convertigo/gradlew\""
fi

ENV_FILE="$BRAIN/.env.c8o-brain.generated"
{
  echo "# Généré par scripts/setup.sh — source avec: source $ENV_FILE"
  echo "export C8O_AI_BRAIN=\"$BRAIN\""
  if [[ ${#PROJECTS[@]} -gt 0 ]]; then
    echo "export CONVERTIGO_PROJECT=\"${PROJECTS[0]}\""
    echo "export CONVERTIGO_PROJECT_SEARCH_ROOT=\"$ROOT\""
  fi
} > "$ENV_FILE"
echo ""
echo "Fichier écrit: $ENV_FILE"
echo "  source \"$ENV_FILE\""

# Installation harness Python (venv local optionnelle)
VENV="$BRAIN/harness/.venv"
if [[ "${C8O_INSTALL_HARNESS:-1}" == "1" ]]; then
  if [[ ! -d "$VENV" ]]; then
    python3 -m venv "$VENV"
  fi
  # shellcheck disable=SC1091
  source "$VENV/bin/activate"
  pip install -q -e "$BRAIN/harness"
  echo ""
  echo "Harness installé dans $VENV (pip install -e harness)."
  echo "Test: CONVERTIGO_PROJECT=\"\${CONVERTIGO_PROJECT:-}\" $VENV/bin/cli-anything-convertigo engine tasks"
fi

echo ""
echo "Templates Cursor : copie templates/.cursorrules et templates/GLOBAL_SKILLS.md vers la racine de ton workspace si besoin."
echo "Versions NGX 8.3 / 8.4 : voir templates/versions-manifest.yaml"
echo "Système expert (méthode + mémoire) : lire $BRAIN/SYSTEM.md"
