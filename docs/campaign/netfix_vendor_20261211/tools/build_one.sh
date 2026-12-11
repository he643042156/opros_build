#!/bin/bash
# Build one recovered vendor module against kernel #152 (build151, Module.symvers
# d2af9a22...) and restore Module.symvers afterwards (single-module modpost rule).
set -u
R=/home/free/xg-040g-md/fwdfast_rea
C=$R/work/pon_campaign/netfix_vendor_20261211
KSRC=$R/work/kernel149/linux-6.18.60-151-src
KOBJ=$R/work/kernel149/build151
XC=/home/free/openwrt-ppe-nss/staging_dir/toolchain-aarch64_cortex-a53_gcc-14.4.0_musl/bin/aarch64-openwrt-linux-musl-
export STAGING_DIR=/home/free/openwrt-ppe-nss/staging_dir
mod=$1
tag=$(basename "$mod")
mkdir -p "$C/logs" "$C/kos"
cp -f "$KOBJ/Module.symvers" "$C/logs/Module.symvers.bak.$tag"
sha256sum "$KOBJ/Module.symvers" > "$C/logs/symvers_before_$tag.txt"
make -C "$KSRC" O="$KOBJ" M="$C/src/$mod" ARCH=arm64 CROSS_COMPILE="$XC" modules \
	> "$C/logs/build_$tag.log" 2>&1
RC=$?
cp -f "$C/src/$mod"/*.ko "$C/kos/" 2>/dev/null
sha256sum "$KOBJ/Module.symvers" > "$C/logs/symvers_after_$tag.txt"
cp -f "$C/logs/Module.symvers.bak.$tag" "$KOBJ/Module.symvers"
echo "BUILD_RC=$RC"
grep -E '^(  CC|  LD|  MODPOST|ERROR|WARNING|.*error:)' "$C/logs/build_$tag.log" | tail -20
ls -la "$C/kos"/*.ko 2>/dev/null
