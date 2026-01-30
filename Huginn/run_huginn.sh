#!/usr/bin/env bash
set -euo pipefail

SCOUT="${1:-github_helpwanted}"
SCOUT_PATH="$HOME/BTW/Huginn/scouts/${SCOUT}.py"

if [ ! -f "$SCOUT_PATH" ]; then
  echo "[ERROR] Scout not found: $SCOUT_PATH"
  echo "Available scouts:"
  ls -1 "$HOME/BTW/Huginn/scouts" | sed 's/\.py$//' || true
  exit 1
fi

python3 "$SCOUT_PATH"
