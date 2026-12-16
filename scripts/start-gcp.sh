#!/usr/bin/env bash
# Runs the Cloud Run function on this machine: http://localhost:8080/stats
# Usage: scripts/start-gcp.sh   (extra arguments go to functions-framework, e.g. --port 8081)
set -euo pipefail
cd "$(dirname "$0")/.."

exec uv run functions-framework --source src/providers/google/main.py --target statistics --port 8080 "$@"
