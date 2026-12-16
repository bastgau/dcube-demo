#!/usr/bin/env bash
# Copies the business logic (src/application) into each src/providers/<cloud> folder.
# Each folder becomes self-contained and deployable as is, without a package registry.
# The copy is ignored by git: the source of truth stays src/application.
# Usage: scripts/build.sh [-q|--quiet]   (quiet: prints nothing but errors)
set -euo pipefail
cd "$(dirname "$0")/.."

quiet=
case "${1:-}" in
  -q | --quiet) quiet=1 ;;
  "") ;;
  *) echo "Unknown option: $1" >&2 && exit 1 ;;
esac
log() { [ -n "$quiet" ] || echo "$1"; }

for target in src/providers/*/; do
  rm -rf "${target}application"
  log "business logic removed from ${target}application"
done

for target in src/providers/*/; do
  cp -r src/application "${target}application"
  find "${target}application" -name __pycache__ -type d -prune -exec rm -rf {} +
  log "business logic copied to ${target}application"
done
