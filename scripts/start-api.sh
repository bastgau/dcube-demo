#!/usr/bin/env bash
# Runs the FastAPI app alone, without any provider: http://localhost:8000/docs
# Usage: scripts/start-api.sh   (extra arguments go to uvicorn, e.g. --port 8001)
# Saving a file under src/ restarts the server.
set -euo pipefail
cd "$(dirname "$0")/.."

exec uv run uvicorn http_api:app --reload --reload-dir src --port 8000 "$@"
