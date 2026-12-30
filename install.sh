#!/bin/sh
# Download the tested Blood Web executable. No root privileges or compiler needed.
set -eu
version=v0.3.0
base="https://github.com/slashml/blood-web/releases/download/$version"
case "$(uname -s)-$(uname -m)" in
  Linux-x86_64)
    target=linux-x86_64
    digest=f3acc80dc1777172e1cd295a00960959c57a16b32305e1dc3bda3f86365d5fd6 ;;
  Linux-aarch64|Linux-arm64)
    target=linux-arm64
    digest=3c5df45160baeb48a98b083e464947a9fa6f6bc7160ca69e7237813208a31d82 ;;
  Darwin-arm64)
    major=$(sw_vers -productVersion | cut -d. -f1)
    if [ "$major" -lt 15 ]; then
      echo 'Blood Web requires macOS 15 or newer. See the Docker option in the README.' >&2
      exit 1
    fi
    target=macos-arm64
    digest=826ded22eefac5389c4afc3a96e7369e530215588a6f579bc701c9b005e53146 ;;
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
