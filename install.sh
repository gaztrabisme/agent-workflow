#!/usr/bin/env bash
# Set up one coding agent on this machine. No network, safe to run again.
#   ./install.sh --host=claude [--hooks] [--dry-run]      hosts: claude, codex, gemini, copilot, generic
#   ./install.sh --sync=check|once|watch|service --host=claude --host=codex ...
set -euo pipefail
[[ "${HOME:-}" = /* ]] || { echo "An absolute HOME is required" >&2; exit 2; }
exec python3 -I "$(cd "$(dirname "$0")" && pwd)/config/portable.py" "$@"
