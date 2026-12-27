#!/bin/sh
# Download the tested Blood Web executable. No root privileges or compiler needed.
set -eu
version=v0.2.0
base="https://github.com/slashml/blood-web/releases/download/$version"
case "$(uname -s)-$(uname -m)" in
  Linux-x86_64)
    target=linux-x86_64
    digest=ccb7fc0893f12f6213d2e25ab097dcbb14910af89acd16403c7f1085ea79433b ;;
  Linux-aarch64|Linux-arm64)
    target=linux-arm64
    digest=50d343df23751245850b81c17eca07321c0c964c1fc69b27dd29a9d6b1036162 ;;
  Darwin-arm64)
    major=$(sw_vers -productVersion | cut -d. -f1)
    if [ "$major" -lt 15 ]; then
      echo 'Blood Web requires macOS 15 or newer. See the Docker option in the README.' >&2
      exit 1
    fi
    target=macos-arm64
    digest=81597e762b38abaaf9e979cc6271b18afc0dca5d3e221c89a6f159ceee90bfca ;;
  *) echo 'Supported platforms: Linux x86_64 or ARM64 (glibc), macOS 15+ ARM64.' >&2; exit 1 ;;
esac
dest=${BLOOD_WEB_INSTALL_DIR:-"$HOME/.local/bin"}
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
curl --proto '=https' --proto-redir '=https' -fsSL --retry 3 "$base/blood-web-$target.tar.gz" -o "$tmp/server.tar.gz"
(
  cd "$tmp"
  if command -v sha256sum >/dev/null; then
    echo "$digest  server.tar.gz" | sha256sum -c -
  else
    echo "$digest  server.tar.gz" | shasum -a 256 -c -
  fi
  tar -xzf server.tar.gz blood-web
  ./blood-web --help | grep -q Usage
)
mkdir -p "$dest"
if [ -e "$dest/blood-web" ] || [ -L "$dest/blood-web" ]; then
  echo "Already exists: $dest/blood-web. Choose another BLOOD_WEB_INSTALL_DIR." >&2
  exit 1
fi
install -m 755 "$tmp/blood-web" "$dest/blood-web"
printf 'Installed Blood Web %s. Run "%s/blood-web" serve DIR\n' "$version" "$dest"
