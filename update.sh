#!/usr/bin/env bash
# Cross-platform POSIX updater for NLP-agent (macOS, Linux, Git Bash/WSL).
# Upgrades OpenCode v1, OpenCode v2, Claude Code, and/or Pi (https://pi.dev/)
# installations and migrates ./nlp-spec/ task workspaces.

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

if command -v python3 >/dev/null 2>&1; then
  exec python3 -I "${SCRIPT_DIR}/update.py" "$@"
elif command -v python >/dev/null 2>&1; then
  exec python -I "${SCRIPT_DIR}/update.py" "$@"
else
  echo "Error: python3 or python is required to run update.sh" >&2
  exit 1
fi
