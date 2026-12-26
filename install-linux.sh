#!/usr/bin/env bash
# Install just the pinned compiler into a new directory on Linux x86-64.
set -euo pipefail
dest=${1:?Pass a new directory for the compiler}
mkdir "$dest"
cd "$dest"
curl -fsSL --retry 3 https://github.com/anomalyco/blood/releases/download/v0.0.23/blood-0.0.23-linux-x86_64.tar.gz -o blood.tar.gz
echo '22bc7b4896607dfc0d69dab91db54416b94367b81646e77d12054f682866ec9a  blood.tar.gz' | sha256sum -c -
tar xf blood.tar.gz
rm blood.tar.gz
