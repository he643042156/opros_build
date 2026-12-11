#!/bin/bash
# #150-diag (SLUB_DEBUG+KMEMLEAK) full-stack instances: per-cache memory A/B.
set -u
CASE=${1:-fixed}; ACT=${2:-start}
W=/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/realdevice_merge/staging/wp12/pon_campaign/pkthook_consume_20261211
KERNEL=/home/free/xg-040g-md/fwdfast_rea/work/kernel149/build150slabdiag/arch/arm64/boot/Image.gz
KERNEL_SHA=b65759a474bbc3924749daa7ff907dfd4ac5fa512b03fc675f9ddd792e0f5557
DTB=/home/free/xg-ros/qemu-xg/virt-qemu-2g2c.dtb
DTB_SHA=7c1859f68ea7ea73b70d207f0d8b630ec03554ceec5218d3190d0fdc2e049d14
MANIFEST=$W/qemu/gapfix.manifest.json
D=/tmp/pkthook_diag; mkdir -p "$D"
if [ "$CASE" = fixed ]; then INITRD=$W/qemu/initrd-diag-fixed.cpio; BASE=378; MAC=52:54:00:12:34:b3
else INITRD=$W/qemu/initrd-diag-unfixed.cpio; BASE=379; MAC=52:54:00:12:34:b4; fi
LOG=$W/qemu/console-diag-$CASE.log; SOCK=$D/$CASE-console.sock; MON=$D/$CASE-monitor.sock; PID=$D/$CASE-qemu.pid
EARLY=$(python3 -c "import json;print(json.load(open(\"$MANIFEST\"))[\"load_early\"])")
LATE=$(python3 -c "import json;print(json.load(open(\"$MANIFEST\"))[\"load_late\"])")
PON=/airoha-pon-frontend-core.ko,/airoha-en7572.ko,/airoha-xpon.ko
BOOTARGS="console=ttyAMA0,115200 ignore_loglevel rdinit=/init mtdram.total_size=8192 mtdparts=mtdram0:64k(boot),64k(p1),-(p2) ros.elf=/nova/bin/loader ros.keepinit=1 ros.bg=/nova/bin/sstore,/nova/bin/mode,/nova/bin/crossfig,/usr/sbin/pon-launch ros.boardname=xg-040g-md ros.nicup=1 ros.novirtiotest=1 ros.ueventinject=1 ros.norename=1 ros.dbgsh=2222 panic=0 panic_on_warn=0 nf_conntrack.enable_hooks=1 ros.insmod=$EARLY ros.insmodlate=$LATE ros.insmoddelay=1 ros.insmodpon=$PON ros.insmodpondelay=45"
case "$ACT" in
start)
  for x in "$KERNEL:$KERNEL_SHA" "$DTB:$DTB_SHA"; do p=${x%:*}; h=${x#*:}; [ "$(sha256sum "$p" | awk "{print \$1}")" = "$h" ] || { echo "identity fail $p"; exit 1; }; done
  rm -f "$LOG" "$SOCK" "$MON" "$PID"
  qemu-system-aarch64 -M virt -cpu cortex-a53 -m 2048 -smp 2 -dtb "$DTB" -kernel "$KERNEL" -initrd "$INITRD" -append "$BOOTARGS" \
    -chardev "socket,id=ser0,path=$SOCK,server=on,wait=off,logfile=$LOG" -serial chardev:ser0 -monitor "unix:$MON,server=on,wait=off" \
    -netdev "user,id=mgmt,net=10.0.2.0/24,host=10.0.2.2,dhcpstart=10.0.2.15,hostfwd=tcp:127.0.0.1:${BASE}84-10.0.2.15:22,hostfwd=tcp:127.0.0.1:${BASE}92-10.0.2.15:2222" \
    -device "virtio-net-device,netdev=mgmt,mac=$MAC" -display none -no-reboot -daemonize -pidfile "$PID"
  echo "started diag-$CASE pid=$(cat "$PID") initrd=$(sha256sum "$INITRD" | awk "{print \$1}") dbgsh=127.0.0.1:${BASE}92";;
stop)
  [ -f "$PID" ] && kill "$(cat "$PID")" 2>/dev/null; sleep 1; rm -f "$SOCK" "$MON" "$PID"; echo "stopped diag-$CASE";;
status) [ -f "$PID" ] && kill -0 "$(cat "$PID")" 2>/dev/null && echo "running pid=$(cat "$PID")" || echo stopped;;
*) echo usage; exit 2;;
esac
