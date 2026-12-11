#!/bin/sh
# Generate SHA256SUMS for the NETFIX vendor-REA deliverable directory.
# Excludes: build/ temp tree, QEMU raw images (cpio + Image.gz),
# regenerable vendor source copies and patch work trees, REA .err logs,
# and the manifest itself.
set -eu
cd /home/free/xg-040g-md/fwdfast_rea/work/pon_campaign/netfix_vendor_20261211
find . -type f \
  -not -path './build/*' \
  -not -path './SHA256SUMS' \
  -not -path './qemu/*.cpio' \
  -not -path './qemu/Image.gz-*' \
  -not -path './src/wglog/wireguard/*' \
  -not -path './src/wglog/pristine/*' \
  -not -path './src/wglog/patch_new/*' \
  -not -path './src/wglog/patch_old/*' \
  -not -path './src/wglog/checktree/*' \
  -not -path './src/wglog-ref/*' \
  -not -path './src/kernel894d/patch_new/*' \
  -not -path './src/kernel894d/patch_old/*' \
  -not -path './src/kernel894d/checktree/*' \
  -not -name '*.err' \
  | LC_ALL=C sort | xargs -d '\n' sha256sum > SHA256SUMS
echo "SHA256SUMS lines: $(wc -l < SHA256SUMS)"
sha256sum SHA256SUMS
