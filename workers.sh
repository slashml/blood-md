#!/usr/bin/env bash
# Linux process supervisor for Blood Web folder serving. Run with Bash 5.1+.
set -euo pipefail

if [[ $OSTYPE != linux* ]] || (( BASH_VERSINFO[0] < 5 || (BASH_VERSINFO[0] == 5 && BASH_VERSINFO[1] < 1) )); then
  echo 'workers.sh requires Linux and Bash 5.1+' >&2
  exit 2
fi
if [[ $# != 2 || ! $1 =~ ^[1-9][0-9]{0,2}$ ]] || (( $1 > 256 )) || [[ ! -d $2 ]]; then
  echo 'Usage: ./workers.sh COUNT DIRECTORY (COUNT must be 1 to 256)' >&2
  exit 2
fi

server="$(dirname "$0")/blood-web"
workers=()
cleanup() {
  trap '' INT TERM HUP
  if (( ${#workers[@]} )); then
    kill -TERM "${workers[@]}" 2>/dev/null || true
    wait || true
  fi
}
trap cleanup EXIT
trap 'exit 0' INT TERM HUP

# Keep the usual exclusive listener for one worker.
export BLOOD_WEB_REUSEPORT=0
if (( $1 > 1 )); then export BLOOD_WEB_REUSEPORT=1; fi
for ((i=0; i<$1; ++i)); do
  "$server" serve "$2" &
  workers+=("$!")
done
# Fail the group if a worker fails, including a clean but unexpected exit.
wait -n || true
echo 'Blood Web worker exited unexpectedly, stopping all workers' >&2
exit 1
