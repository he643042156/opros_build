#!/bin/bash
# Thin wrapper: build wp12merge_gate.ko from opros_dev/tests against the
# generic modules in opros_fwdfast.  (Per design D5, build keeps only the
# runner; the gate source lives in opros_dev.)
#
# Usage:
#   KDIR=<patched kernel tree> TOOLCHAIN=<toolchain> ./harness/gate/run_gate.sh
set -u
B=$(cd "$(dirname "$0")/../.." && pwd)
K=${KDIR:?KDIR is required (patched 6.18.60 kernel tree)}
T=${TOOLCHAIN:?TOOLCHAIN is required (PONWRT staging toolchain)}
CROSS=${CROSS_COMPILE:-aarch64-openwrt-linux-musl-}
F=$B/opros_fwdfast
D=$B/opros_dev
GATE=$D/tests/wp12merge_gate
COMMON=$F/modules

export PATH=$T/bin:$PATH
export STAGING_DIR=$T

[ -d "$GATE" ] || { echo "MISSING $GATE (submodule not initialized?)" >&2; exit 2; }
[ -f "$COMMON/switch_work_c6/switch.h" ] || { echo "MISSING $COMMON/switch_work_c6/switch.h" >&2; exit 2; }

echo "KDIR  : $K"
echo "COMMON: $COMMON"
echo "GATE  : $GATE"

if [ "${CHECK_ONLY:-0}" = "1" ]; then
	echo "CHECK_ONLY=1: paths OK"
	exit 0
fi

make -C "$K" M="$GATE" COMMON="$COMMON" ARCH=arm64 \
	CROSS_COMPILE="$CROSS" modules
rc=$?
[ $rc -eq 0 ] && [ -f "$GATE/wp12merge_gate.ko" ] && \
	echo "wp12merge_gate.ko: $(stat -c %s "$GATE/wp12merge_gate.ko") B  sha256=$(sha256sum "$GATE/wp12merge_gate.ko" | awk '{print $1}')"
exit $rc
