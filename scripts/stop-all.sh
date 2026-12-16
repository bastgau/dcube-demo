#!/usr/bin/env bash
# Stops the local servers of the project: whatever listens on their ports.
# Usage: scripts/stop-all.sh [--list] [port ...]   (--list: only show what would be stopped)
set -euo pipefail

list=
if [ "${1:-}" = --list ]; then list=1 && shift; fi
# vercel dev, F5 Vercel, Lambda, Azure, FastAPI, Cloud Run, Azure debugger, Azurite (3 ports)
ports=("${@:-}")
[ -n "${1:-}" ] || ports=(3000 3001 3002 7071 8000 8080 9091 10000 10001 10002)

# PIDs listening on a port, read from /proc (the dev container has neither lsof nor fuser).
listeners() {
  local inode fd
  for inode in $(awk -v p="$(printf ':%04X' "$1")" '$4 == "0A" && $2 ~ p"$" { print $10 }' \
    /proc/net/tcp /proc/net/tcp6); do
    for fd in /proc/[0-9]*/fd/*; do
      if [ "$(readlink "$fd" 2>/dev/null)" = "socket:[$inode]" ]; then
        fd=${fd#/proc/}
        echo "${fd%%/*}"
      fi
    done
  done | sort -un
}

found=
for port in "${ports[@]}"; do
  for pid in $(listeners "$port"); do
    found=1
    name=$(tr '\0' ' ' <"/proc/$pid/cmdline" 2>/dev/null | cut -c1-80) || true
    if [ -n "$list" ]; then
      echo "port $port: PID $pid  $name"
    elif kill "$pid" 2>/dev/null; then
      echo "port $port: stopped PID $pid  $name"
    fi
  done
done
[ -n "$found" ] || echo "Nothing is running."
