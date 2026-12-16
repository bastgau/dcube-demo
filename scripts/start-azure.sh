#!/usr/bin/env bash
# Runs the Azure function on this machine: http://localhost:7071/stats
# Usage: scripts/start-azure.sh   (extra arguments go to func start, e.g. --port 7072)
set -euo pipefail
cd "$(dirname "$0")/.."

[ -n "${SKIP_BUILD:-}" ] || scripts/build.sh --quiet # SKIP_BUILD: start-all.sh already did it

source .venv/bin/activate   # func needs the `application` package installed in .venv
# AzureWebJobsStorage=UseDevelopmentStorage=true (local.settings.json) needs Azurite.
# Start it unless it already runs, and stop it when func stops.
if ! (exec 3<>/dev/tcp/127.0.0.1/10000) 2>/dev/null; then
  azurite --silent --skipApiVersionCheck --location /tmp/azurite &
  trap 'kill $! 2>/dev/null || true' EXIT
fi

cd src/providers/azure

# STOP_ON_SAVE (set by the F5 task, .vscode/tasks.json): stop the server as soon as a source file
# is saved. Press F5 again to restart it with the new code.
if [ -n "${STOP_ON_SAVE:-}" ]; then
  stamp=$(mktemp)
  (
    while sleep 1; do
      if [ -n "$(find . ../../application ../../http_api -maxdepth 1 \( -name '*.py' -o -name '*.json' \) -newer "$stamp")" ]; then
        echo "File saved: stopping the server."
        pkill -P $$ -x func
        break
      fi
    done
  ) &
  watcher=$!
  # "|| true": being stopped on save is not a failure of the task.
  func start "$@" || true
  kill "$watcher" 2>/dev/null || true
  rm -f "$stamp"
else
  func start "$@"
fi
