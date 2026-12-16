#!/usr/bin/env bash
# Deploys src/providers/vercel to Vercel (free Hobby plan possible). Requires `vercel login`.
# First run: the CLI asks to create or link a project (folder src/providers/vercel/.vercel/).
set -euo pipefail
cd "$(dirname "$0")/.."

scripts/build.sh --quiet
cd src/providers/vercel
vercel deploy --prod

echo "Cleanup: vercel project rm <project-name>   (or from the dashboard)"
