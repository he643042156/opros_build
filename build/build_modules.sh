#!/bin/bash
# Two-stage module orchestration for the multi-repo layout.
#
#   Stage 1 (opros_fwdfast): packet_hook -> phy_helper -> switch_work_c6 ->
#            bridge2 -> classifiers -> protocol modules -> mesh -> ovpn
#   Stage 2 (opros_dev):     en7581_fp backend (alder_eth reference not built)
#
# Usage (from the opros_build root):
#   KDIR=<patched 6.18.60 kernel tree> \
#   TOOLCHAIN=<PONWRT>/staging_dir/toolchain-aarch64_cortex-a53_gcc-14.4.0_musl \
#   ./build/build_modules.sh
#
#   CHECK_ONLY=1 ./build/build_modules.sh   # pathing smoke, no build
set -u

B=$(cd "$(dirname "$0")/.." && pwd)
D=$B/opros_dev
F=$B/opros_fwdfast
K=${KDIR:?KDIR is required (patched 6.18.60 kernel tree)}
T=${TOOLCHAIN:?TOOLCHAIN is required (PONWRT staging toolchain)}
CROSS=${CROSS_COMPILE:-aarch64-openwrt-linux-musl-}
CHECK=${CHECK_ONLY:-0}

export PATH=$T/bin:$PATH
export STAGING_DIR=$T

rc_all=0

echo "=== stage 1: generic modules (opros_fwdfast) ==="
if [ ! -x "$F/modules/build_all.sh" ]; then
	echo "MISSING $F/modules/build_all.sh (submodule not initialized?)" >&2
	exit 2
fi
KDIR="$K" TOOLCHAIN="$T" WORK="$F/modules" CHECK_ONLY="$CHECK" \
	CROSS_COMPILE="$CROSS" "$F/modules/build_all.sh" || rc_all=1

echo
echo "=== stage 2: platform backend (opros_dev) ==="
if [ ! -x "$D/modules/build_backend.sh" ]; then
	echo "MISSING $D/modules/build_backend.sh (submodule not initialized?)" >&2
	exit 2
fi
KDIR="$K" TOOLCHAIN="$T" COMMON="$F/modules" CHECK_ONLY="$CHECK" \
	CROSS_COMPILE="$CROSS" "$D/modules/build_backend.sh" || rc_all=1

if [ "$CHECK" = "1" ]; then
	echo
	echo "CHECK_ONLY=1: pathing OK (no build invoked)"
	exit $rc_all
fi

echo
echo "=== products ==="
for ko in \
	"$F/modules/packet_hook/packet_hook.ko" \
	"$F/modules/phy_helper/phy_helper.ko" \
	"$F/modules/switch_work_c6/switch.ko" \
	"$F/modules/bridge2/bridge2.ko" \
	"$F/modules/mesh/mesh.ko" \
	"$F/modules/ovpn/ovpn.ko" \
	"$D/modules/en7581_fp/en7581_fp.ko" \
	"$K/drivers/net/bonding/bonding.ko" \
	"$K/drivers/net/ppp/ppp_generic.ko"
do
	if [ -f "$ko" ]; then
		printf "%-70s %10s B  %s\n" "$ko" "$(stat -c %s "$ko")" "$(sha256sum "$ko" | awk '{print $1}')"
	fi
done

echo
if [ -f "$K/Module.symvers" ]; then
	echo "kernel Module.symvers: $(sha256sum "$K/Module.symvers" | awk '{print $1}')"
	echo "baseline             : b2d2f7c81da1dc42e8ec57c07081a56504f136dcf1211a874a24f853e3b2754b"
fi
exit $rc_all
