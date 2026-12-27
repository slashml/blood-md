#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
docker build --platform linux/amd64 -t blood-web:test .
id=
trap 'if [[ -n "$id" ]]; then docker rm -f "$id"; fi' EXIT
for mode in site static template; do
  set --
  if [[ "$mode" == static ]]; then set -- index.html; fi
  if [[ "$mode" == template ]]; then set -- hello.html --template; fi
  id=$(docker run -d --platform linux/amd64 --read-only -e PORT=9090 -p 127.0.0.1::9090 blood-web:test "$@")
  url="http://$(docker port "$id" 9090/tcp)"
  curl -fsS --max-time 5 --retry 6 --retry-connrefused "$url/health" | grep -qx ok || { docker logs "$id"; exit 1; }
  if [[ "$mode" == site ]]; then
    curl -fsS "$url/" | cmp examples/site/index.html -
    curl -fsS "$url/guide/" | cmp examples/site/guide/index.html -
    curl -fsS -H 'Accept: text/markdown' "$url/guide" | cmp examples/site/guide/index.md -
    curl -fsS "$url/assets/drop.png" | cmp examples/site/assets/drop.png -
    curl -fsS "$url/llms.txt" | cmp examples/site/llms.txt -
  elif [[ "$mode" == static ]]; then
    curl -fsS "$url/" | cmp index.html -
  else
    curl -fsS "$url/hello/Ada" | cmp <(sed 's/{{name}}/Ada/g' hello.html) -
  fi
  docker rm -f "$id"
  id=
done
