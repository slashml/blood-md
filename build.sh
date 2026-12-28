#!/bin/bash
# Run from this directory with Blood 0.0.23 on PATH.
cd "$(dirname "$0")"
set -euo pipefail
here=$(pwd)
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
git clone -q --depth=1 -b v0.0.23 https://github.com/anomalyco/blood.git "$work/src"
test "$(git -C "$work/src" rev-parse HEAD)" = f3fc22cb0beab5bef698feaf274a7d472deb61af
git -C "$work/src" apply "$here/sendfile.patch"
mkdir -p "$work/ws"/{pkg,docs}
cp package.blood main.blood "$work/ws/docs/"
cp workspace.txt "$work/ws/workspace.blood"
cd "$work/ws"
cp -R ../src/pkg/{html,schedule,tls,http,verify} pkg/
cp -R ../src/std .
BLOOD_STD_STORE=0 blood build --release docs.main -o "$here/blood-web"
# Older checkouts and scripts invoke the original executable name.
ln -sfn blood-web "$here/blood-html"
