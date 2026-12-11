#!/bin/bash
# Own full-stack QEMU instances for the packet_hook RX consume-balance wave.
# Usage: run_consume_qemu.sh fixed|c3only start|stop|status
set -u
CASE=${1:-fixed}; ACT=${2:-start}
W=/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/realdevice_merge/staging/wp12/pon_campaign/pkthook_consume_20261211
KERNEL=/home/free/xg-040g-md/fwdfast_rea/work/kernel149/build151/arch/arm64/boot/Image.gz
KERNEL_SHA=f2bfb3954bd9143f6417cc95068a4f6119e0d91b3dbaa6fb2a98cd2fd41c3063
DTB=/home/free/xg-ros/qemu-xg/virt-qemu-2g2c.dtb
DTB_SHA=7c1859f68ea7ea73b70d207f0d8b630ec03554ceec5218d3190d0fdc2e049d14
MANIFEST=$W/qemu/initrd-boot82-f1f2.cpio.manifest.json
D=/tmp/pkthook_consume
mkdir -p "$D"
if [ "$CASE" = fixed ]; then
  INITRD=$W/qemu/initrd-fixed.cpio; BASE=376
  MAC=52:54:00:12:34:b1
else
  INITRD=$W/qemu/initrd-c3only.cpio; BASE=377
  MAC=52:54:00:12:34:b2
fi
LOG=$W/qemu/console-$CASE.log
SOCK=$D/$CASE-console.sock
MON=$D/$CASE-monitor.sock
PID=$D/$CASE-qemu.pid
EARLY=$(python3 -c "import json;print(json.load(open(\"$MANIFEST\"))[\"load_early\"])")
LATE=$(python3 -c "import json;print(json.load(open(\"$MANIFEST\"))[\"load_late\"])")
PON=/airoha-pon-frontend-core.ko,/airoha-en7572.ko,/airoha-xpon.ko
BOOTARGS="console=ttyAMA0,115200 ignore_loglevel rdinit=/init mtdram.total_size=8192 mtdparts=mtdram0:64k(boot),64k(p1),-(p2) ros.elf=/nova/bin/loader ros.keepinit=1 ros.bg=/nova/bin/sstore,/nova/bin/mode,/nova/bin/crossfig,/usr/sbin/pon-launch ros.boardname=xg-040g-md ros.nicup=1 ros.novirtiotest=1 ros.ueventinject=1 ros.norename=1 ros.dbgsh=2222 panic=0 panic_on_warn=0 nf_conntrack.enable_hooks=1 ros.insmod=$EARLY ros.insmodlate=$LATE ros.insmoddelay=1 ros.insmodpon=$PON ros.insmodpondelay=45"
start() {
  for x in "$KERNEL:$KERNEL_SHA" "$DTB:$DTB_SHA"; do
    p=${x%:*}; h=${x#*:}
    [ "$(sha256sum "$p" | awk '{print $1}')" = "$h" ] || { echo "identity fail $p"; exit 1; }
  done
  [ -f "$INITRD" ] || { echo "missing initrd $INITRD"; exit 1; }
  rm -f "$LOG" "$SOCK" "$MON" "$PID"
  qemu-system-aarch64 -M virt -cpu cortex-a53 -m 2048 -smp 2 -dtb "$DTB" \
    -kernel "$KERNEL" -initrd "$INITRD" -append "$BOOTARGS" \
    -chardev "socket,id=ser0,path=$SOCK,server=on,wait=off,logfile=$LOG" -serial chardev:ser0 \
    -monitor "unix:$MON,server=on,wait=off" \
    -netdev "user,id=mgmt,net=10.0.2.0/24,host=10.0.2.2,dhcpstart=10.0.2.15,ipv4=on,ipv6=on,hostfwd=tcp:127.0.0.1:${BASE}84-10.0.2.15:22,hostfwd=tcp:127.0.0.1:${BASE}92-10.0.2.15:2222,hostfwd=tcp:127.0.0.1:${BASE}83-10.0.2.15:23,hostfwd=tcp:127.0.0.1:${BASE}80-10.0.2.15:80,hostfwd=tcp:127.0.0.1:${BASE}81-10.0.2.15:8291,hostfwd=udp:127.0.0.1:${BASE}78-10.0.2.15:5678,hostfwd=udp:127.0.0.1:${BASE}61-10.0.2.15:20561,hostfwd=udp:127.0.0.1:${BASE}67-10.0.2.15:67,hostfwd=udp:127.0.0.1:${BASE}68-10.0.2.15:68" \
    -device "virtio-net-device,netdev=mgmt,mac=$MAC" \
    -netdev "hubport,id=hp2,hubid=8" \
    -device "virtio-net-device,netdev=hp2,mac=52:54:00:12:35:02" \
    -netdev "hubport,id=hp3,hubid=8" \
    -device "virtio-net-device,netdev=hp3,mac=52:54:00:12:35:03" \
    -display none -no-reboot -daemonize -pidfile "$PID"
  echo "started $CASE pid=$(cat "$PID") initrd=$(sha256sum "$INITRD" | awk '{print $1}') log=$LOG dbgsh=127.0.0.1:${BASE}92 ssh=127.0.0.1:${BASE}84"
}
stop() {
  if [ -f "$PID" ] && kill -0 "$(cat "$PID")" 2>/dev/null; then
    kill "$(cat "$PID")"; sleep 1
    kill -9 "$(cat "$PID")" 2>/dev/null || true
  fi
  rm -f "$SOCK" "$MON" "$PID"
  echo "stopped $CASE"
}
case "$ACT" in
  start) start ;;
  stop) stop ;;
  status) [ -f "$PID" ] && kill -0 "$(cat "$PID")" 2>/dev/null && echo "running pid=$(cat "$PID")" || echo stopped ;;
  *) echo "usage: $0 fixed|c3only start|stop|status"; exit 2 ;;
esac
