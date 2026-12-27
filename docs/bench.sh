#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
./prepare.sh
PORT=8096 ../blood-web serve dist &
a=$!
node baseline.cjs &
b=$!
trap 'kill "$a" "$b" 2>/dev/null || true' EXIT
sleep 1
kill -0 "$a" "$b"
./check.sh
node -v
for path in / /getting-started.md /llms.txt; do
 for port in 8096 8097; do
  file=${path:1}; curl -fsS "http://127.0.0.1:$port$path" | cmp - "public/${file:-index.html}"
 done
 for trial in 1 2 3; do
  ports="8096 8097"
  if [[ "$trial" == 2 ]]; then ports="8097 8096"; fi
  for port in $ports; do
   url="http://127.0.0.1:$port$path"
   wrk -t1 -c8 -d1s "$url" >/dev/null
   result=$(wrk -t1 -c8 -d3s --latency "$url")
   if grep -Eq 'Socket errors|Non-2xx' <<< "$result"; then echo "$result"; exit 1; fi
   awk -v name="$path $port $trial" '/99%/{p=$2}/Requests\/sec:/{print name,$2,p}' <<< "$result"
  done
 done
done
