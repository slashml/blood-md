#!/usr/bin/env bash
# Materialize the precompiled reader at each guide URL, and pair it with its Markdown.
set -euo pipefail
cd "$(dirname "$0")"
stage=$(mktemp -d ./dist.XXXXXXXX)
trap 'rm -rf "$stage"' EXIT
cp public/* "$stage/"
for page in public/*.md; do
  cp public/index.html "$stage/$(basename "$page" .md).html"
done
cp public/introduction.md "$stage/index.md"
if [[ -e dist && ! -f dist/.blood-web-generated ]]; then
  echo "Move the existing docs/dist directory before running prepare.sh" >&2
  exit 1
fi
chmod 755 "$stage"
touch "$stage/.blood-web-generated"
rm -rf ./dist
mv "$stage" dist
