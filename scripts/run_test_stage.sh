#!/bin/bash
# Run the held-out test, resuming from saved rows if the process stops.
set -euo pipefail
cd "$(dirname "$0")/.."
export PYTHONPATH=src:scripts
readonly MAX_ATTEMPTS=3

for ((attempt = 1; attempt <= MAX_ATTEMPTS; attempt++)); do
  echo "$(date '+%H:%M:%S') START test (attempt $attempt)"
  if caffeinate -i nice -n 15 uv run python scripts/run_test.py; then
    echo "$(date '+%H:%M:%S') TEST STAGE COMPLETE"
    exit 0
  fi
  sleep 10
done
echo "$(date '+%H:%M:%S') TEST STAGE FAILED"
exit 1
