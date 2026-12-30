#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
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
cp -R examples/site "$work/site"
site="$work/site"
cp "$site/shortcuts.html" "$site/foo.html"
for name in app.6437b3ac3846.css app.000000000000.css app.css page.6437b3ac3846.html; do
    printf abc > "$site/assets/$name"
done
dd if=/dev/zero of="$site/assets/module.wasm" bs=4096 count=1 2>/dev/null
mkdir "$site/.private"
echo hidden > "$site/.draft.md"
echo hidden > "$site/.private/page.html"
echo private > "$work/private.md"
ln -s ../private.md "$site/link.md"
ln -s guide "$site/linked"
export PORT=$((20000 + RANDOM))
base=http://127.0.0.1:$PORT
./blood-web serve "$site" &
pid=$!
fetch() { curl --noproxy '*' --max-time 5 -sS "$@"; }
for attempt in {1..80}; do
    kill -0 "$pid"
    if fetch -f "$base/health" >/dev/null 2>&1; then break; fi
    sleep 0.05
done
kill -0 "$pid"
test "$(fetch -f "$base/health")" = ok
check() {
    local path=$1 file=$2 type=$3 accept=${4:-'*/*'} status=${5:-200}
    echo "GET $path ($accept) -> $status $file"
    test "$(fetch -o "$work/body" -D "$work/headers" -w '%{http_code}' -H "Accept: $accept" "$base$path")" = "$status"
    grep -Eiq "^content-type: *($type)(;|[[:space:]]|$)" "$work/headers"
    cmp "$site/$file" "$work/body"
}
fetch -fI "$base/assets/app.6437b3ac3846.css?v=1" | grep -Fi 'Cache-Control: public, max-age=31536000, immutable'
for name in app.000000000000.css app.css page.6437b3ac3846.html; do
    fetch -fI "$base/assets/$name" | tr -d '\r' | grep -ix 'Cache-Control: public, max-age=60'
done
wasm="$base/assets/module.wasm"
fetch -f -H 'Accept-Encoding: gzip;q=1, identity;q=0' -D "$work/headers" -o "$work/module.gz" "$wasm"
cat "$work/headers"
grep -Fi 'Content-Encoding: gzip' "$work/headers"
gzip -dc "$work/module.gz" | cmp - "$site/assets/module.wasm"
fetch -fI -H 'Accept-Encoding: GZip;Q=0.8' "$wasm" | grep -Fi 'Content-Encoding: gzip'
fetch -f -H 'Accept-Encoding: gzip;q=0, *;q=1' "$wasm" | cmp - "$site/assets/module.wasm"
test "$(fetch -o /dev/null -w '%{http_code}' -H 'Accept-Encoding: *;q=0' "$wasm")" = 406
check / index.html text/html
check /index.html index.html text/html
check / index.md text/markdown text/markdown
check /index.md index.md text/markdown
check /foo foo.html text/html
check /foo.html foo.html text/html
check /shortcuts.html shortcuts.html text/html
check /shortcuts shortcuts.html text/html
check /shortcuts shortcuts.html text/html 'text/html, text/markdown'
check /shortcuts shortcuts.md text/markdown text/markdown
check /shortcuts.md shortcuts.md text/markdown
for path in /guide /guide/ /guide/index.html; do
    check "$path" guide/index.html text/html
done
check /guide guide/index.md text/markdown text/markdown
check /guide/ guide/index.md text/markdown text/markdown
check /guide/index.md guide/index.md text/markdown
check /llms.txt llms.txt text/plain
check /assets/site.css assets/site.css text/css
check /assets/site.js assets/site.js 'application/javascript|text/javascript'
check /assets/drop.png assets/drop.png image/png
for path in /missing /.draft.md /.private/page.html /link.md /linked/index.html; do
    check "$path" 404.html text/html '*/*' 404
done
check '/shortcuts?x=1' shortcuts.html text/html
fetch -f -H 'Accept-Encoding: gzip' -D "$work/gzip-h" "$base/" -o "$work/body.gz"
grep -qi '^content-encoding: gzip' "$work/gzip-h"
gzip -dc "$work/body.gz" | cmp "$site/index.html" -
echo "Folder routes passed."

# A stray body after HEAD would corrupt the following response on this socket.
python3 - "$PORT" "$site" <<'PY'
import gzip, http.client, pathlib, sys
conn = http.client.HTTPConnection("127.0.0.1", int(sys.argv[1]), timeout=5)
root = pathlib.Path(sys.argv[2])
conn.connect()
original = conn.sock
for path, filename, status, encoding in [
    ("/", "index.html", 200, "identity"),
    ("/", "index.html", 200, "gzip"),
    ("/missing", "404.html", 404, "identity"),
    ("/assets/drop.png", "assets/drop.png", 200, "identity"),
]:
    for method in ("HEAD", "GET"):
        conn.request(method, path, headers={"Accept-Encoding": encoding})
        response = conn.getresponse()
        assert response.status == status
        assert response.getheader("Content-Encoding", "identity") == encoding
        data = response.read()
        assert conn.sock is original
        if method == "HEAD":
            size = int(response.getheader("Content-Length"))
            assert data == b""
        else:
            assert len(data) == size
            if encoding == "gzip":
                data = gzip.decompress(data)
            assert data == (root / filename).read_bytes()
conn.request("POST", "/")
assert conn.getresponse().status == 405
conn.close()
print("Persistent HEAD/GET framing and method checks passed.")
PY
