#!/usr/bin/env bash
set -euo pipefail

world="${1:-warehouse}"
timeout_secs="${2:-120}"
deadline=$((SECONDS + timeout_secs))

while (( SECONDS < deadline )); do
  if ign service -l 2>/dev/null | grep -q "/world/${world}/control"; then
    exit 0
  fi
  sleep 2
done

echo "Timed out waiting for Ignition world '${world}'" >&2
exit 1

