#!/usr/bin/env bash
# Runs the Lambda function on this machine: http://localhost:3002/stats
# Usage: scripts/start-amazon.sh   (restart it after editing the code)
set -euo pipefail
cd "$(dirname "$0")/.."

[ -n "${SKIP_BUILD:-}" ] || scripts/build.sh --quiet # SKIP_BUILD: start-all.sh already did it

exec uv run python scripts/debug-amazon.py --keep-running
