#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
export NODE_ENV=production NEXT_TELEMETRY_DISABLED=1
node -v
npm ci --ignore-scripts --no-audit --no-fund
npm ls --depth=0
cp ../hello.html fixture.html
node_modules/.bin/next build --webpack
pids=()
trap 'for pid in "${pids[@]}"; do kill "$pid" 2>/dev/null || true; done' EXIT
node_modules/.bin/next start -H 127.0.0.1 -p 8104 & pids+=($!)
node servers.mjs & pids+=($!)
PORT=8100 ../blood-html fixture.html --template & pids+=($!)
python3 measure.py
