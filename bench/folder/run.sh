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

root="$PWD/docs/public"
rounds=$n
seconds_per_trial=3
if [[ -n ${SWEEP:-} || ${LARGE_HTML:-0} == 1 ]]; then
  root="$work/site"
  mkdir "$root"
  cp docs/public/index.html "$root/"
  paths=()
  files=()
  case "${SWEEP:-}" in
    headers) sizes=(home) ;;
    low) sizes=(32 48 64 80 96 home) ;;
    high) sizes=(112 128 160 192 256 384 512) ;;
    "") sizes=(1024 4096) ;;
    *) exit 2 ;;
  esac
  if [[ ${SWEEP:-} == headers ]]; then
    : "${BASELINE_BIN:?}"
    names=(early nginx 4k 8k 16k)
    n=5
    rounds=5
    seconds_per_trial=2
    export BLOOD_WEB_SENDFILE=1
  elif [[ -n ${SWEEP:-} ]]; then
    : "${SPARE_BIN:?}" "${BASELINE_BIN:?}"
    export BLOOD_WEB_SENDFILE=0
    names[2]=spare-1m
    sha256sum "$SPARE_BIN"
    rounds=3
    seconds_per_trial=2
  fi
  for size in "${sizes[@]}"; do
    if [[ $size == home ]]; then
      paths+=(/)
      files+=("$root/index.html")
    else
      paths+=("/$size.html")
      files+=("$root/$size.html")
      python3 - "$root/$size.html" "$size" <<'PYTHON'
import sys
with open(sys.argv[1], 'xb') as output:
    output.write(b'<p>' + b'x' * (int(sys.argv[2]) * 1024 - 7) + b'</p>')
PYTHON
    fi
  done
fi

echo "Revision $(git rev-parse HEAD)"
uname -srmo
lscpu | grep -E '^(CPU\(s\):|Model name:|Thread\(s\) per core:)'
dpkg-query -W nginx caddy wrk
sha256sum ./blood-web "${files[@]}"
wc -c "${files[@]}"
echo "HTTP/1.1 loopback, plain HTTP, identity encoding, 2 client threads, 8 connections"
echo "Each measured run lasts ${seconds_per_trial}s after a 1s warmup. Server order rotates each round."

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
        root "$root";
        index index.html;
    }
}
CONF
BLOOD_WEB_PUBLIC=0 PORT="${ports[0]}" ./blood-web serve "$root" >"$work/blood.log" 2>&1 &
pids+=("$!")
nginx -p "$work/" -c "$work/nginx.conf" >"$work/nginx.log" 2>&1 &
pids+=("$!")
if [[ ${SWEEP:-} == headers ]]; then
  BLOOD_WEB_TUNE=4k BLOOD_WEB_PUBLIC=0 PORT="${ports[2]}" ./blood-web serve "$root" >"$work/original.log" 2>&1 &
elif [[ -n ${SWEEP:-} ]]; then
  BLOOD_WEB_PUBLIC=0 PORT="${ports[2]}" "$SPARE_BIN" serve "$root" >"$work/spare.log" 2>&1 &
else
  caddy file-server --listen "127.0.0.1:${ports[2]}" --root "$root" >"$work/caddy.log" 2>&1 &
fi
pids+=("$!")

if [[ ${SWEEP:-} == headers ]]; then
  for i in 3 4; do
    BLOOD_WEB_TUNE="${names[i]}" BLOOD_WEB_PUBLIC=0 PORT="${ports[i]}" ./blood-web serve "$root" >"$work/$i.log" 2>&1 &
    pids+=("$!")
  done
elif [[ -n ${BASELINE_BIN:-} ]]; then
  BLOOD_WEB_SENDFILE=0 BLOOD_WEB_PUBLIC=0 PORT="${ports[3]}" "$BASELINE_BIN" serve "$root" >"$work/base.log" 2>&1 &
  pids+=("$!")
  if [[ ${SWEEP:-} != headers ]]; then
    sed -e 's/sendfile on/sendfile off/' -e "s/:${ports[1]};/:${ports[4]};/" -e 's/nginx.pid/control.pid/' "$work/nginx.conf" > "$work/control.conf"
    nginx -p "$work/" -c "$work/control.conf" >"$work/control.log" 2>&1 &
    pids+=("$!")
  fi
fi

# Verify all responses before collecting a single timing.
for j in "${!paths[@]}"; do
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
if [[ ${SWEEP:-} == headers ]]; then
  grep -E 'Linux sendfile snapshot: [1-9]' "$work/original.log"
  for i in 3 4; do grep "Linux sendfile snapshot" "$work/$i.log"; done
fi
client=()
if [[ ${SWEEP:-} == headers ]]; then
  lscpu -p=cpu,core,socket
  read -r server_cpu client_cpu < <(python3 - <<'PYCPU'
import os
from pathlib import Path
cpus=sorted(os.sched_getaffinity(0))
def core(i):
    return Path(f"/sys/devices/system/cpu/cpu{i}/topology/thread_siblings_list").read_text()
print(cpus[0], next(i for i in cpus if core(i)!=core(cpus[0])))
PYCPU
)
  for pid in "${pids[@]}"; do taskset -apc "$server_cpu" "$pid"; done
  client=(taskset -c "$(cat /sys/devices/system/cpu/cpu$client_cpu/topology/thread_siblings_list)")
fi
ticks=$(getconf CLK_TCK)
cpu() { awk '{u+=$14;s+=$15} END {print u,s}' /proc/"$1"/stat 2>/dev/null; }
for j in "${!paths[@]}"; do
  for ((round=0; round<rounds; round++)); do
    for slot in "${!names[@]}"; do
      i=$(((round + slot + j) % n))
      url="http://127.0.0.1:${ports[i]}${paths[j]}"
      kill -0 "${pids[i]}"
      echo "=== ${paths[j]} ${names[i]} trial $((round+1)) ==="
      for seconds in 1 "$seconds_per_trial"; do
        read -r u0 s0 < <(cpu "${pids[i]}")
        /usr/bin/time -f "%U %S" -o "$work/client.cpu" "${client[@]}" wrk -s "$work/latency.lua" -t2 -c8 -d"${seconds}s" --latency -H 'Accept-Encoding: identity' "$url" >"$work/wrk"
        if grep -Eq 'Socket errors|Non-2xx' "$work/wrk" || ! awk '/Requests\/sec:/{ok=($2>0)} END{exit !ok}' "$work/wrk"; then
          cat "$work/wrk"
          exit 1
        fi
      done
      read -r u1 s1 < <(cpu "${pids[i]}")
      read -r cu cs < "$work/client.cpu"
      awk -v u=$((u1-u0)) -v s=$((s1-s0)) -v hz="$ticks" -v c="$cu" -v k="$cs" '/requests in/{printf "CPU_us %.3f %.3f %.3f %.3f\n",u*1e6/hz/$1,s*1e6/hz/$1,c*1e6/$1,k*1e6/$1}' "$work/wrk"
      cat "$work/wrk"
      awk -v name="${names[i]}" -v path="${paths[j]}" -v trial="$((round+1))" \
        '/99%/{p99=$2} /Requests\/sec:/{print path,name,trial,$2,p99}' "$work/wrk" >> "$work/results"
    done
  done
done
echo "# path server trial requests/sec p99"
cat "$work/results"
python3 - "$work/results" "$n" "${#paths[@]}" "$rounds" <<'PY'
import statistics, sys
from collections import defaultdict
rates = defaultdict(list)
with open(sys.argv[1]) as trials:
    for line in trials:
        path, server, trial, rate, p99 = line.split()
        rates[path, server].append(float(rate))
n = int(sys.argv[2])
assert len(rates) == int(sys.argv[3])*n
print("# path server median_requests/sec")
for (path, server), values in rates.items():
    assert len(values) == int(sys.argv[4])
    print(path, server, statistics.median(values))
PY
