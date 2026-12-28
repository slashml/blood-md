#!/usr/bin/env bash
# From the repository root on Ubuntu 24.04, run ./build.sh then ./bench/folder/run.sh
# with the Ubuntu nginx, caddy, curl and wrk packages installed.
set -euo pipefail
cd "$(dirname "$0")/../.."
export LC_ALL=C
work=$(mktemp -d)
pids=()
cleanup() {
  local status=$?
  for pid in "${pids[@]}"; do kill "$pid" 2>/dev/null || true; done
  for pid in "${pids[@]}"; do wait "$pid" 2>/dev/null || true; done
  if ((status)); then cat "$work"/*.log 2>/dev/null >&2 || true; fi
  rm -rf "$work"
}
trap cleanup EXIT
names=(blood-web nginx caddy)
ports=(18080 18081 18082)
if [[ -n ${BASELINE_BIN:-} ]]; then
  names+=(baseline nginx-no-sendfile)
  ports+=(18083 18084)
  sha256sum "$BASELINE_BIN"
fi
n=${#names[@]}
paths=(/ /llms.txt)
files=(docs/public/index.html docs/public/llms.txt)

if [[ ${LARGE_HTML:-0} == 1 ]]; then
  # Run only in a disposable worktree. Never replace an existing file.
  python3 - <<'PYTHON'
from pathlib import Path
root = Path('docs/public')
for size in (1, 4):
    with (root / f'bench-{size}m.html').open('xb') as f:
        f.write(b'<p>' + b'x' * (size * 1048576 - 7) + b'</p>')
PYTHON
  paths=(/bench-1m.html /bench-4m.html)
  files=(docs/public/bench-1m.html docs/public/bench-4m.html)
fi
echo "Revision $(git rev-parse HEAD)"
uname -srmo
lscpu | grep -E '^(CPU\(s\):|Model name:|Thread\(s\) per core:)'
dpkg-query -W nginx caddy wrk
sha256sum ./blood-web "${files[@]}"
wc -c "${files[@]}"
echo "HTTP/1.1 loopback, plain HTTP, identity encoding, 1 client thread, 8 connections"
echo "Each measured run lasts 3s after a 1s warmup. Server order rotates each round."

# Keep all processes in the foreground, on private ports, without request logs.
cat > "$work/nginx.conf" <<CONF
daemon off;
master_process off;
error_log stderr warn;
pid "$work/nginx.pid";
events {}
http {
    access_log off;
    sendfile on;
    keepalive_requests 1000000;
    client_body_temp_path "$work/client";
    proxy_temp_path "$work/proxy";
    fastcgi_temp_path "$work/fastcgi";
    scgi_temp_path "$work/scgi";
    uwsgi_temp_path "$work/uwsgi";
    server {
        listen 127.0.0.1:${ports[1]};
        root "$PWD/docs/public";
        index index.html;
    }
}
CONF
BLOOD_WEB_PUBLIC=0 PORT="${ports[0]}" ./blood-web serve docs/public >"$work/blood.log" 2>&1 &
pids+=("$!")
nginx -p "$work/" -c "$work/nginx.conf" >"$work/nginx.log" 2>&1 &
pids+=("$!")
caddy file-server --listen "127.0.0.1:${ports[2]}" --root "$PWD/docs/public" >"$work/caddy.log" 2>&1 &
pids+=("$!")

if [[ -n ${BASELINE_BIN:-} ]]; then
  BLOOD_WEB_PUBLIC=0 PORT="${ports[3]}" "$BASELINE_BIN" serve docs/public >"$work/base.log" 2>&1 &
  pids+=("$!")
  sed -e 's/sendfile on/sendfile off/' -e "s/:${ports[1]};/:${ports[4]};/" -e 's/nginx.pid/control.pid/' "$work/nginx.conf" > "$work/control.conf"
  nginx -p "$work/" -c "$work/control.conf" >"$work/control.log" 2>&1 &
  pids+=("$!")
fi

# Verify all responses before collecting a single timing.
for j in 0 1; do
  for i in "${!names[@]}"; do
    url="http://127.0.0.1:${ports[i]}${paths[j]}"
    code=$(curl --noproxy '*' --retry-connrefused --retry 5 --retry-delay 1 --max-time 5 \
      -sS -H 'Accept-Encoding: identity' -o "$work/body" -w '%{http_code}' "$url")
    kill -0 "${pids[i]}"
    [[ $code == 200 ]] || { echo "$url returned $code"; exit 1; }
    cmp "${files[j]}" "$work/body"
    echo "Verified HTTP 200 and identical bytes for ${names[i]} ${paths[j]}"
  done
done

cat > "$work/latency.lua" <<'LUA'
done = function(summary, latency, requests)
  io.write(string.format("p95_us %d\n", latency:percentile(95)))
end
LUA
if [[ ${BLOOD_WEB_SENDFILE:-0} == 1 ]]; then
  grep -E 'Linux sendfile snapshot: [1-9][0-9]* bytes' "$work/blood.log"
fi
for j in 0 1; do
  for round in "${!names[@]}"; do
    for slot in "${!names[@]}"; do
      i=$(((round + slot) % n))
      url="http://127.0.0.1:${ports[i]}${paths[j]}"
      kill -0 "${pids[i]}"
      echo "=== ${paths[j]} ${names[i]} trial $((round+1)) ==="
      for seconds in 1 3; do
        wrk -s "$work/latency.lua" -t1 -c8 -d"${seconds}s" --latency -H 'Accept-Encoding: identity' "$url" >"$work/wrk"
        if grep -Eq 'Socket errors|Non-2xx' "$work/wrk" || ! awk '/Requests\/sec:/{ok=($2>0)} END{exit !ok}' "$work/wrk"; then
          cat "$work/wrk"
          exit 1
        fi
      done
      cat "$work/wrk"
      awk -v name="${names[i]}" -v path="${paths[j]}" -v trial="$((round+1))" \
        '/99%/{p99=$2} /Requests\/sec:/{print path,name,trial,$2,p99}' "$work/wrk" >> "$work/results"
    done
  done
done
echo "# path server trial requests/sec p99"
cat "$work/results"
python3 - "$work/results" "$n" <<'PY'
import statistics, sys
from collections import defaultdict
rates = defaultdict(list)
with open(sys.argv[1]) as trials:
    for line in trials:
        path, server, trial, rate, p99 = line.split()
        rates[path, server].append(float(rate))
n = int(sys.argv[2])
assert len(rates) == 2*n
print("# path server median_requests/sec")
for (path, server), values in rates.items():
    assert len(values) == n
    print(path, server, statistics.median(values))
PY
