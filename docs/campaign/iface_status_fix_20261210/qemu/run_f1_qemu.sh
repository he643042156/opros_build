#!/bin/bash
# F1/F2-semantics QEMU validation (S-5).
#   new = kernel #151 (F1 applied)     -> 5.6-dialect accepted
#   old = kernel #150 (pre-patch)      -> zeroed-base failure reproduced
set -u
R=/home/free/xg-040g-md/fwdfast_rea
K=$R/work/kernel149
B=$R/work/fwdfast_kmod/realdevice_merge/staging/wp12/pon_campaign/iface_status_fix_20261210_work
Q=$B/qemu
TOOL=/home/free/openwrt-ppe-nss/staging_dir/toolchain-aarch64_cortex-a53_gcc-14.4.0_musl
export PATH=$TOOL/bin:$PATH
export STAGING_DIR=/home/free/openwrt-ppe-nss/staging_dir
mkdir -p "$Q/root" "$Q/build"

set -e
aarch64-openwrt-linux-musl-gcc -static -O2 -Wall -o "$Q/root/init" "$Q/src/f1test_init.c"
make -C $K/linux-6.18.60-151-src O=$K/build151 M="$Q/src" ARCH=arm64 \
	CROSS_COMPILE=aarch64-openwrt-linux-musl- modules > "$Q/build/module_build.log" 2>&1
cp -f "$Q/src/f1test_module.ko" "$Q/root/f1test_module.ko"
(cd "$Q/root" && find . | cpio -o -H newc) > "$Q/initrd-f1test.cpio"
set +e

run_one() {
	name=$1 image=$2
	rm -f "$Q/console-$name.log"
	timeout 240 qemu-system-aarch64 -M virt -cpu cortex-a53 -m 512 -smp 2 \
		-kernel "$image" -initrd "$Q/initrd-f1test.cpio" \
		-append "console=ttyAMA0 panic=-1 loglevel=7" \
		-display none -no-reboot -serial "file:$Q/console-$name.log"
	echo "run $name rc=$?"
}

run_one new $K/build151/arch/arm64/boot/Image
run_one old $K/build150/arch/arm64/boot/Image

echo "=== new kernel (#151) ==="
grep -E "F1TEST (START|compat |compat sentinel|modern_handshake|modern |modern sentinel|F2SEM|RESULT|FAILCHECK)" "$Q/console-new.log"
echo "=== old kernel (#150 negative control) ==="
grep -E "F1TEST (START|compat |compat sentinel|modern_handshake|modern |modern sentinel|F2SEM|RESULT|FAILCHECK)" "$Q/console-old.log"
