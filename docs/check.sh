#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
base=${1:-http://127.0.0.1:8096}
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
check(){
 curl -fsS --max-time 20 -D "$work/h" -o "$work/b" "$base/$1" -H "Accept: ${4:-*/*}"
 cmp "$work/b" "dist/$2"
 grep -qi "^content-type: $3" "$work/h"
}
check '' index.html text/html
check '' introduction.md text/markdown text/markdown
for f in public/*.md; do
 name=$(basename "$f" .md)
 check "$name.md" "$name.md" text/markdown
 check "$name" "$name.md" text/markdown text/markdown
 check "$name" "$name.html" text/html
done
for f in llms.txt llms-full.txt robots.txt; do check "$f" "$f" text/plain; done
check sitemap.xml sitemap.xml application/xml
check index.md introduction.md text/markdown
check index.html index.html text/html
test "$(curl -fsS "$base/health")" = ok
test "$(curl -sS -o /dev/null -w '%{http_code}' "$base/unknown")" = 404
for asset in dist/*.js dist/*.css dist/*.json dist/*.woff2; do
 name=$(basename "$asset")
 curl -fsS --compressed --max-time 20 "$base/$name" -o "$work/b"
 cmp "$work/b" "$asset"
done
echo "Routes passed"
