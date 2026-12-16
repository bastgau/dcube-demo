#!/usr/bin/env bash
# Runs the API and the four providers together; Ctrl+C stops them all.
# Usage: scripts/start-all.sh   (Vercel requires `vercel login`)
set -euo pipefail
cd "$(dirname "$0")/.."

trap 'trap - EXIT INT TERM; kill 0 2>/dev/null' EXIT INT TERM

# start "name" script: runs it in the background, each line of its output prefixed with the name.
start() { "$2" > >(sed -u "s/^/[$1] /") 2>&1 & }

# Copy the shared code once: four builds at the same time would delete each other's copies.
scripts/build.sh --quiet
export SKIP_BUILD=1

start vercel scripts/start-vercel.sh
start azure scripts/start-azure.sh
start google scripts/start-gcp.sh
start amazon scripts/start-amazon.sh
start fastapi scripts/start-api.sh

cat <<'URLS'

  FastAPI  http://localhost:8000/docs
  Azure    http://localhost:7071/stats
  Google   http://localhost:8080/stats
  Amazon   http://localhost:3002/stats
  Vercel   http://localhost:3000/stats

URLS
wait
