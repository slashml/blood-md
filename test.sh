#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
work=$(mktemp -d)
pid=
cleanup() {
    if [[ -n "$pid" ]]; then kill "$pid" 2>/dev/null || true; fi
    rm -rf "$work"
}
trap cleanup EXIT
./blood-web --help | grep -q Usage
port=$((20000 + RANDOM))
get() { curl --noproxy '*' --max-time 3 -fsS "$@"; }
check_page() {
    local mode=$1 page=$2
    echo "Testing $page ($mode)"
    export PORT=$((++port))
    if [[ $mode == template ]]; then
        grep -Fq '{{name}}' "$page"
        ./blood-web "$page" --template &
    elif [[ $page == index.html ]]; then
        ./blood-web &
    else
        ./blood-web "$page" &
    fi
    pid=$!
    base=http://127.0.0.1:$PORT
    for attempt in {1..50}; do
        kill -0 "$pid"
        if get "$base/health" >/dev/null 2>&1; then break; fi
        sleep 0.05
    done
    test "$(get "$base/health")" = ok
    get -D "$work/h" "$base/" -o "$work/root"
    grep -qi 'content-type: text/html' "$work/h"
    grep -qi 'cache-control: public, max-age=60' "$work/h"
    get "$base/index.html" | cmp - "$work/root"
    if [[ $mode == static ]]; then
        cmp "$page" "$work/root"
        test "$(curl -s -o /dev/null -w '%{http_code}' "$base/hello/Ada")" = 404
    else
        sed 's/{{name}}/World/g' "$page" | cmp - "$work/root"
        get -D "$work/h" "$base/hello/Ada" -o "$work/ada"
        grep -qi 'cache-control: no-store' "$work/h"
        sed 's/{{name}}/Ada/g' "$page" | cmp - "$work/ada"
        test "$(curl -s -o /dev/null -w '%{http_code}' "$base/hello/bad.name")" = 400
    fi
    test "$(curl -s -o /dev/null -w '%{http_code}' "$base/missing")" = 404
    kill "$pid"
    wait "$pid" || true
    pid=
}
check_page static index.html
check_page template hello.html
# Release smoke tests unpack only the two bundled pages.
if [[ -d examples || -f main.blood ]]; then
    check_page static examples/landing.html
    check_page template examples/welcome.html
fi
# With no flag, a template-like string must pass through literally.
PORT=$((port+1)) ./blood-web hello.html &
pid=$!
get --retry 3 --retry-connrefused "http://127.0.0.1:$((port+1))/" | cmp - hello.html
echo 'Both modes passed.'
if [[ -f ./test-folder.sh ]]; then
    ./test-folder.sh
fi
