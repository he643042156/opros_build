#!/bin/bash
# Run the backend-slot logic harness natively and under qemu-aarch64.
# Usage: bash run_harness.sh   (expects en7581_slots_harness.c alongside)
set -u
HERE=$(cd "$(dirname "$0")" && pwd)
W=/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/en7581_fp_work_lag
T=/home/free/openwrt-ppe-nss/staging_dir/toolchain-aarch64_cortex-a53_gcc-14.4.0_musl
rc=0

gcc -O2 -Wall -Wextra -I"$W" -o "$HERE/harness_native" \
	"$HERE/en7581_slots_harness.c" || exit 1
"$HERE/harness_native" > "$HERE/harness_native.log" 2>&1
nrc=$?
echo "native rc=$nrc"
tail -1 "$HERE/harness_native.log"
[ $nrc -ne 0 ] && rc=1

export STAGING_DIR=$T
"$T/bin/aarch64-openwrt-linux-musl-gcc" -static -O2 -Wall -Wextra \
	-I"$W" -o "$HERE/harness_aarch64" "$HERE/en7581_slots_harness.c" || exit 1
if command -v qemu-aarch64-static >/dev/null; then
	qemu-aarch64-static "$HERE/harness_aarch64" \
		> "$HERE/harness_qemu_aarch64.log" 2>&1
	qrc=$?
	echo "qemu-aarch64 rc=$qrc"
	tail -1 "$HERE/harness_qemu_aarch64.log"
	[ $qrc -ne 0 ] && rc=1
else
	echo "qemu-aarch64-static not found; aarch64 run skipped"
fi

exit $rc
