#!/bin/bash
# W16-B QEMU prep: FIT70 ramdisk base + QEMU portinfo + v16 JG + four-menu
# package + trace fix13 variant + provider fix13.
# Usage: prep_qemu_w16b.sh [TRACE_SO] [JG_DIR] [PKG] [OUT]
set -eu
S=/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/realdevice_merge/staging/wp12/pon_campaign
W=$S/winbox_impl_20261210_work
Q=$W/qemu
TRACE=${1:-$W/trace/trace-4hd.so}
JGDIR=${2:-$W/jg}
PKG=${3:-$W/pkg/1342177280-fourmenus.mem}
OUT=${4:-$Q/initrd-boot70-w16b.cpio}
BASE=${BASE:-$Q/initrd-boot70-base.cpio}
QEMU_PORTINFO=/tmp/irdcmp/a/ros/lib/modules/6.18.60/misc/portinfo.ko

[ -f "$BASE" ] || { echo "missing base $BASE"; exit 1; }
[ -f "$QEMU_PORTINFO" ] || { echo "missing QEMU portinfo $QEMU_PORTINFO"; exit 1; }
[ -f "$TRACE" ] || { echo "missing trace $TRACE"; exit 1; }
[ -f "$PKG" ] || { echo "missing pkg $PKG"; exit 1; }

mkdir -p "$Q/root"
rm -rf "$Q/root"/*
cd "$Q/root"
cpio -idmu --quiet < "$BASE"

cp "$QEMU_PORTINFO" ros/lib/modules/6.18.60/misc/portinfo.ko
cp "$W/provider/pon-provider-fix13" ros/nova/bin/pon-provider
cp "$TRACE" ros/trace.so
cp "$PKG" ros/nova/lib/console/1342177280.mem

UNIQ=$(python3 -c "import json;print(json.load(open('$JGDIR/patch_meta.json'))['unique'])")
echo "JG: $UNIQ"
cp "$JGDIR/$UNIQ.gz" ros/home/web/webfig/
cp "$JGDIR/roteros.info" ros/home/web/webfig/roteros.info
ln -sfn "$UNIQ.gz" ros/home/web/webfig/roteros.jg.gz

find . | cpio -o -H newc --quiet > "$OUT"
cd "$Q"
sha256sum "$OUT"
ls -la "$OUT"
echo members:
cpio -it < "$OUT" 2>/dev/null | grep -E "pon-provider|portinfo.ko|trace.so|1342177280.mem|roteros" | sort
