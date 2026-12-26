#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
bin="$PWD/blood-md"
work=$(mktemp -d)
pid=
cleanup() {
    if [[ -n "$pid" ]]; then kill "$pid" 2>/dev/null || true; fi
    rm -rf "$work"
}
trap cleanup EXIT
cd "$work"
printf '# Café\n\n**Hello**\n\n<script>alert(1)</script>\n' >'my file.md'
port=$((20000 + RANDOM))
for mode in html raw; do
    export PORT=$((++port))
    args=('my file.md')
    if [[ $mode == raw ]]; then args+=(--raw); fi
    "$bin" "${args[@]}" &
    pid=$!
    base=http://127.0.0.1:$PORT
    get() { curl --noproxy '*' --max-time 3 -fsS "$@"; }
    for attempt in {1..50}; do
        kill -0 "$pid"
        if get "$base/health" >/dev/null 2>&1; then break; fi
        sleep 0.05
    done
    test "$(get "$base/health")" = ok
    get -D headers "$base/index.md" -o raw
    cmp raw 'my file.md'
    grep -qi 'content-type: text/markdown' headers
    get -H 'Accept: text/markdown' "$base/" -D headers -o accepted
    cmp raw accepted
    grep -qi 'vary: accept' headers
    get -D headers "$base/index.html" -o page
    grep -qi 'content-type: text/html' headers
    grep -q '<strong>Hello</strong>' page
    if grep -q '<script>' page; then exit 1; fi
    get "$base/" -o root
    if [[ $mode == raw ]]; then cmp raw root; else cmp page root; fi
    test "$(curl --noproxy '*' --max-time 3 -sS -o /dev/null -w '%{http_code}' "$base/missing")" = 404
    kill "$pid"
    wait "$pid" || true
    pid=
done
echo 'Both modes passed.'
