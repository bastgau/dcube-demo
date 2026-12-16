#!/usr/bin/env bash
# Runs the Lambda function on this machine: http://localhost:3002/stats
# Usage: scripts/start-amazon.sh   (restart it after editing the code)
set -euo pipefail
cd "$(dirname "$0")/.."

exec uv run python scripts/debug-amazon.py --keep-running
