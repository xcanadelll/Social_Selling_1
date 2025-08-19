#!/usr/bin/env bash
# Helper script to run Codacy analysis inside WSL
# Usage: ./scripts/run_codacy_wsl.sh [--full]
# Requires: curl, bash, chmod, internet access

set -euo pipefail

REPO_DIR="/mnt/c/ai-cookbook - copia"
CLI_PATH="${REPO_DIR}/codacy"

if [ ! -d "$REPO_DIR" ]; then
  echo "[ERROR] Expected repo at $REPO_DIR (adjust path if you renamed the folder)." >&2
  exit 1
fi

cd "$REPO_DIR"

if [ ! -x "$CLI_PATH" ]; then
  echo "[INFO] Downloading Codacy CLI..."
  # Use -f to fail on server errors, -L to follow redirects.
  curl -fL "https://github.com/codacy/codacy-cli/releases/latest/download/codacy-linux" -o "$CLI_PATH"
  chmod +x "$CLI_PATH"

  # Verify the downloaded file is an executable
  if ! file "$CLI_PATH" | grep -q "executable"; then
    echo "[ERROR] Downloaded file is not a valid executable. Please check the URL or network." >&2
    rm "$CLI_PATH" # Clean up corrupted file
    exit 1
  fi
fi

TOOLS=(pylint trivy eslint)

for tool in "${TOOLS[@]}"; do
  echo "\n[INFO] Running Codacy tool: $tool"
  "$CLI_PATH" analyze --tool "$tool" --directory . || echo "[WARN] $tool finished with non-zero status"
 done

echo "\n[INFO] Combined analysis (all tools)"
"$CLI_PATH" analyze --directory .

echo "\n[INFO] Done. Reports are in ./.codacy/ (if generated)."
