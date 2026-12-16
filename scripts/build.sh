#!/usr/bin/env bash
# Copies the business logic (src/application) into each src/providers/<cloud> folder.
# Each folder becomes self-contained and deployable as is, without a package registry.
# The copy is ignored by git: the source of truth stays src/application.
set -euo pipefail
cd "$(dirname "$0")/.."

for target in src/providers/*/; do
  rm -rf "${target}application" "${target}http_api"
  echo "shared code removed from ${target}"
done

for target in src/providers/*/; do
  cp -r src/application src/http_api "${target}"
  find "${target}application" "${target}http_api" -name __pycache__ -type d -prune -exec rm -rf {} +
  echo "shared code copied to ${target}"
done
