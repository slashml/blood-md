#!/usr/bin/env bash
# Split the precompiled reader into per-guide routes and shared assets.
set -euo pipefail
cd "$(dirname "$0")"
stage=$(mktemp -d ./dist.XXXXXXXX)
trap 'rm -rf "$stage"' EXIT
cp public/* "$stage/"
python3 -B template/pages.py "$stage"
cp public/introduction.md "$stage/index.md"
if [[ -e dist && ! -f dist/.blood-web-generated ]]; then
  echo "Move the existing docs/dist directory before running prepare.sh" >&2
  exit 1
fi
chmod 755 "$stage"
touch "$stage/.blood-web-generated"
rm -rf ./dist
mv "$stage" dist
