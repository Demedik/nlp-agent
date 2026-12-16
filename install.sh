#!/usr/bin/env bash
# Cross-platform POSIX installer for NLP-agent (macOS, Linux, Git Bash/WSL).
# Supports OpenCode v1 (--opencode-v1), OpenCode v2 (--opencode-v2 / default),
# Claude Code (--claude), Pi (https://pi.dev/, --pi), and all (--all).

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

if command -v python3 >/dev/null 2>&1; then
  exec python3 -I "${SCRIPT_DIR}/install.py" "$@"
elif command -v python >/dev/null 2>&1; then
  exec python -I "${SCRIPT_DIR}/install.py" "$@"
else
  echo "Error: python3 or python is required to run install.sh" >&2
  exit 1
fi
