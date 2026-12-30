#!/usr/bin/env bash
# Requires the server built from this checkout, Blood 0.0.23 and wasm-ld.
set -euo pipefail
work=$(mktemp -d)
pid=
cleanup() {
    if [[ -n "$pid" ]]; then
        kill "$pid" 2>/dev/null || true
        wait "$pid" 2>/dev/null || true
    fi
    rm -rf "$work"
}
trap cleanup EXIT
(
    cd "$work"
    git init -q
    git fetch --depth=1 https://github.com/anomalyco/blood-web.git 49f7dca595840836a4edbdd2894113de9f5e3cd0
    git checkout -q --detach FETCH_HEAD
    mkdir -p target
    for app in counter todo; do
        blood build "$app.root" -o "target/$app.wasm" --emit cdylib --target wasm32-unknown-unknown --opt z
    done
    blood build landing.main -o target/landing-build
    ./target/landing-build
)
site="$work/target/landing-dist"
for direct in 0 1; do
    export PORT=$((20000 + RANDOM))
    BLOOD_WEB_DIRECT=$direct ./blood-web serve "$site" &
    pid=$!
    curl -fsS --retry 6 --retry-connrefused "http://127.0.0.1:$PORT/health"
    kill -0 "$pid"
    python3 - "$site" "$PORT" <<'PY'
import gzip, http.client, json, pathlib, sys

site = pathlib.Path(sys.argv[1])
client = http.client.HTTPConnection("127.0.0.1", int(sys.argv[2]), timeout=5)
short = "public, max-age=60"
long = "public, max-age=31536000, immutable"

def check(url, file, mime, policy=short, status=200, coding="identity", accept=None):
    client.request("GET", url, headers={"Accept-Encoding": accept or coding})
    r = client.getresponse()
    print(url, r.status, r.getheader("Content-Type"), r.getheader("Cache-Control"))
    assert r.status == status and r.getheader("Cache-Control") == policy
    assert r.getheader("Content-Type").split(";")[0] in mime.split()
    data = r.read()
    assert r.getheader("Content-Encoding", "identity") == coding
    if coding == "gzip":
        data = gzip.decompress(data)
    assert data == (site / file).read_bytes()
    return data

manifest = json.loads(check("/build-manifest.json", "build-manifest.json", "application/json"))
for page in manifest["pages"]:
    check(page["route"], page["file"], "text/html")
check("/demo/", "demo/index.html", "text/html")
check("/missing", "404.html", "text/html", "no-store", 404)
check("/site.webmanifest", "site.webmanifest", "application/manifest+json")
check("/sitemap.xml", "sitemap.xml", "application/xml text/xml")
check("/robots.txt", "robots.txt", "text/plain")
types = {"css": "text/css", "js": "text/javascript application/javascript", "wasm": "application/wasm"}
assert {"counter.wasm", "todo.wasm", "styles.css"} <= manifest["assets"].keys()
assert manifest["runtime"] in manifest["assets"].values()
for url in manifest["assets"].values():
    for coding in ("identity", "gzip"):
        check(url, url.lstrip("/"), types[url.rsplit(".", 1)[1]], long, coding=coding)
    if url.endswith(".wasm"):
        check(url, url.lstrip("/"), "application/wasm", long, coding="gzip",
              accept="gzip;q=1, identity;q=0")
client.close()
PY
    kill "$pid"
    wait "$pid" || true
    pid=
done
