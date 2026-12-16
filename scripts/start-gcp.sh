#!/usr/bin/env bash
# Runs the Cloud Run service on this machine: http://localhost:8080/stats
# Usage: scripts/start-gcp.sh   (restart it after editing the code)
set -euo pipefail
cd "$(dirname "$0")/.."

[ -n "${SKIP_BUILD:-}" ] || scripts/build.sh --quiet # SKIP_BUILD: start-all.sh already did it

exec uv run python scripts/debug-gcp.py --keep-running
