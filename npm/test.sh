#!/bin/sh
set -eu
root=$(pwd)
tmp=$(mktemp -d)
trap 'if [ -n "${pid:-}" ]; then kill "$pid" 2>/dev/null || :; fi; rm -rf "$tmp"' EXIT
pkg=$(npm pack --silent --pack-destination "$tmp")
cd "$tmp"
export XDG_CACHE_HOME="$tmp/test cache"
npx --yes --offline --package="file:$tmp/$pkg" blood-web --help | grep -q Usage
npm install --offline --no-audit --no-fund --ignore-scripts "./$pkg"
npx --offline blood-web --help | grep -q Usage
cp -R "$root/examples/site" 'sample docs'
# Force a failure if the second invocation attempts another download.
mkdir offline
printf '#!/bin/sh\nexit 1\n' > offline/curl
chmod +x offline/curl
PATH="$tmp/offline:$PATH" PORT=8089 ./node_modules/.bin/blood-web serve 'sample docs' &
pid=$!
url=http://127.0.0.1:8089/shortcuts
curl -fsS --retry 5 --retry-delay 1 --retry-connrefused "$url" -o html
cmp html 'sample docs/shortcuts.html'
curl -fsS -H 'Accept: text/markdown' "$url" -o markdown
cmp markdown 'sample docs/shortcuts.md'
