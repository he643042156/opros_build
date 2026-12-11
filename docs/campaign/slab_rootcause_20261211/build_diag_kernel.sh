#!/bin/bash
# Diagnostic QEMU-only kernel build: #150 config + SLUB_DEBUG + DEBUG_KMEMLEAK.
# Never for the board. Same source tree and toolchain as build150.
set -eu
K=/home/free/xg-040g-md/fwdfast_rea/work/kernel149
SRC=$K/linux-6.18.60-150-src
O=$K/build150slabdiag
mkdir -p "$O"
cp -f "$K/build150/.config" "$O/.config"
"$SRC/scripts/config" --file "$O/.config" \
  -e SLUB_DEBUG -e DEBUG_KMEMLEAK -e DEBUG_KMEMLEAK_AUTO_SCAN \
  -d SLUB_DEBUG_ON -d DEBUG_KMEMLEAK_DEFAULT_OFF
export PATH=/home/free/openwrt-ppe-nss/staging_dir/toolchain-aarch64_cortex-a53_gcc-14.4.0_musl/bin:$PATH
export STAGING_DIR=/home/free/openwrt-ppe-nss/staging_dir
make -C "$SRC" O="$O" ARCH=arm64 CROSS_COMPILE=aarch64-openwrt-linux-musl- olddefconfig
grep -E 'CONFIG_SLUB_DEBUG=|CONFIG_DEBUG_KMEMLEAK=|CONFIG_DEBUG_KMEMLEAK_AUTO_SCAN=|CONFIG_SLUB_DEBUG_ON=|CONFIG_DEBUG_KMEMLEAK_DEFAULT_OFF=' "$O/.config"
date -u
make -C "$SRC" O="$O" ARCH=arm64 CROSS_COMPILE=aarch64-openwrt-linux-musl- -j12 Image.gz
date -u
sha256sum "$O/arch/arm64/boot/Image.gz"
