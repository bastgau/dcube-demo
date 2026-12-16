#!/usr/bin/env bash
# Runs the Vercel function on this machine: http://localhost:3000/stats
# Usage: scripts/start-vercel.sh   (extra arguments go to vercel dev). Requires `vercel login`.
set -euo pipefail
cd "$(dirname "$0")/.."

[ -n "${SKIP_BUILD:-}" ] || scripts/build.sh --quiet # SKIP_BUILD: start-all.sh already did it

cd src/providers/vercel
exec vercel dev --listen 3000 "$@"
