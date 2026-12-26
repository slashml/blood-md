#!/bin/sh
# Download the tested Blood Web executable. No root privileges or compiler needed.
set -eu
version=v0.1.0
base="https://github.com/slashml/blood-web/releases/download/$version"
case "$(uname -s)-$(uname -m)" in
  Linux-x86_64)
    target=linux-x86_64
    digest=335dec6c5af1d993303bdd25f79ba2c9ee2bca048feb0300b978ed6006fbecdc ;;
  Linux-aarch64|Linux-arm64)
    target=linux-arm64
    digest=edccf5a83f5fe503fcc1c7b25edcebb789b49a49aff3fed55a84857b3f91f174 ;;
  Darwin-arm64)
    major=$(sw_vers -productVersion | cut -d. -f1)
    if [ "$major" -lt 15 ]; then
      echo 'Blood Web requires macOS 15 or newer. See the Docker option in the README.' >&2
      exit 1
    fi
    target=macos-arm64
    digest=9db03f0811759ea6cc0e11ecfbafcff52bffc5a12928747491d0a22436f62170 ;;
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
printf 'Installed Blood Web %s. Run "%s/blood-web" index.html\n' "$version" "$dest"
