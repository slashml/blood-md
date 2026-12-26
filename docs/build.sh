#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
cp ../{package.blood,workspace.txt,build.sh} main.blood "$work/"
"$work/build.sh"
cp "$work/blood-html" blood-site
