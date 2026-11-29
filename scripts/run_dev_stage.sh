#!/bin/bash
# Wait for mains power, then calibrate power, collect development runs and tune.
set -euo pipefail
cd "$(dirname "$0")/.."
export PYTHONPATH=src:scripts
readonly MAX_ATTEMPTS=3

run_step() {
  local attempt
  for ((attempt = 1; attempt <= MAX_ATTEMPTS; attempt++)); do
    echo "$(date '+%H:%M:%S') START $* (attempt $attempt)"
    if caffeinate -i nice -n 15 uv run python "$@"; then
      echo "$(date '+%H:%M:%S') DONE $*"
      return 0
    fi
    sleep 10
  done
  echo "$(date '+%H:%M:%S') FAILED $*"
  return 1
}

echo "$(date '+%H:%M:%S') WAITING for mains power"
until pmset -g batt | grep -q "AC Power"; do sleep 20; done

[[ -f config/power_profile.json ]] || run_step scripts/calibrate_power.py
run_step scripts/collect_dev.py
run_step scripts/tune.py
echo "$(date '+%H:%M:%S') DEV STAGE COMPLETE"
