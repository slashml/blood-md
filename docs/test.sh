#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
./prepare.sh
export PORT=8096
../blood-web serve dist &
pid=$!
trap 'kill "$pid" 2>/dev/null || true' EXIT
curl --retry-connrefused --retry 4 --retry-delay 1 -fsS "http://127.0.0.1:$PORT/health" >/dev/null
kill -0 "$pid"
./check.sh "http://127.0.0.1:$PORT"
