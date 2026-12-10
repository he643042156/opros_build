#!/bin/bash
# W16-C QEMU prep: FIT70-family ramdisk base + QEMU portinfo + v17 JG
# three-piece + four-menu package + trace-4hd + provider fix13.
set -eu
S=/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/realdevice_merge/staging/wp12/pon_campaign
C=$S/dialog_polish_20261210_work
Q=$C/qemu
JGDIR=${JGDIR:-$C/build}
OUT=${OUT:-$Q/initrd-boot73-w16c.cpio}
BASE=$Q/inputs/initrd-boot70-base.cpio
QEMU_PORTINFO=/tmp/irdcmp/a/ros/lib/modules/6.18.60/misc/portinfo.ko

[ -f "$BASE" ] || { echo missing base; exit 1; }
[ -f "$QEMU_PORTINFO" ] || { echo missing QEMU portinfo; exit 1; }
[ -f "$JGDIR/patch_meta.json" ] || { echo missing jg meta; exit 1; }

rm -rf "$Q/root"
mkdir -p "$Q/root"
cd "$Q/root"
cpio -idmu --quiet < "$BASE"

cp "$QEMU_PORTINFO" ros/lib/modules/6.18.60/misc/portinfo.ko 2>/dev/null || cp "$QEMU_PORTINFO" ros/lib/modules/6.18.60/misc/portinfo.ko
cp "$Q/inputs/pon-provider-fix13" ros/nova/bin/pon-provider
cp "$Q/inputs/trace-4hd.so" ros/trace.so
cp "$Q/inputs/1342177280-fourmenus.mem" ros/nova/lib/console/1342177280.mem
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
cpio -it < "$OUT" 2>/dev/null | grep -E 'pon-provider|portinfo.ko|trace.so|1342177280.mem|roteros' | sort
