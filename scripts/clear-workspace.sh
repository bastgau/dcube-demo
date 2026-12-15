#!/usr/bin/env bash
# Remove the generated and local files, to start again from scratch.
set -euo pipefail

cd "$(dirname "${BASH_SOURCE[0]}")/.."   # project root, wherever the script is run from

rm -rf .venv .ruff_cache .devcontainer/.env
find . -name .git -prune -o -type d -name __pycache__ -prune -exec rm -rf {} +

echo "Workspace cleared. Rebuild the dev container to start again."
