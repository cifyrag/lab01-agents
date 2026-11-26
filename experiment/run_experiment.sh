#!/usr/bin/env bash
# Runs every query of queries.json once on three systems: one-shot, manual agent, ADK agent.
# Raw outputs go to experiment/raw/. Usage: bash experiment/run_experiment.sh [query id ...]
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
RAW="$ROOT/experiment/raw"
mkdir -p "$RAW"
PAUSE="${PAUSE:-15}"
ids=("$@")
[ ${#ids[@]} -eq 0 ] && ids=(1 2 3 4 5)

(cd "$ROOT/adk-agent" && agents-cli run --start-server "Привіт" > "$RAW/adk_warmup.log" 2>&1)

for id in "${ids[@]}"; do
  q=$(python3 -c "import json,sys;print(next(x['query'] for x in json.load(open(sys.argv[1])) if x['id']==int(sys.argv[2])))" "$ROOT/experiment/queries.json" "$id")
  echo "== $id: $q"
  (cd "$ROOT/manual-agent" && uv run python main.py "$q" --mode oneshot > "$RAW/q${id}_oneshot.log" 2>&1)
  sleep "$PAUSE"
  (cd "$ROOT/manual-agent" && uv run python main.py "$q" > "$RAW/q${id}_agent.log" 2>&1)
  sleep "$PAUSE"
  start=$(python3 -c "import time;print(time.time())")
  (cd "$ROOT/adk-agent" && agents-cli run -v "$q" > "$RAW/q${id}_adk.log" 2>&1)
  end=$(python3 -c "import time;print(time.time())")
  python3 -c "import sys;print(f'ADK wall time: {float(sys.argv[2])-float(sys.argv[1]):.2f} s')" "$start" "$end" >> "$RAW/q${id}_adk.log"
  sleep "$PAUSE"
done

(cd "$ROOT/adk-agent" && agents-cli run --stop-server > /dev/null 2>&1)
echo done
