#!/usr/bin/env bash
# Sends the same requests to each URL. Usage: ./demo.sh <url> [<url> ...]
# Local example: ./demo.sh http://localhost:7071 http://localhost:8080
set -u
for URL in "$@"; do
  URL="${URL%/}"
  echo "=== $URL"
  echo "--- GET /stats?from=2000 (downloads the CSV and computes)"
  curl -s -w "\n  [HTTP %{http_code} in %{time_total} s]\n" "$URL/stats?from=2000"
  echo "--- GET /stats?from=abc (expected 400)"
  curl -s -w "\n  [HTTP %{http_code}]\n" "$URL/stats?from=abc"
  echo
done
