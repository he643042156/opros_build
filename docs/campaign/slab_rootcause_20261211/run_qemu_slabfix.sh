#!/bin/bash
# QEMU fixtest instance #3: diag kernel + initrd with the patched packet_hook
# (packet_hook_rx consumes the deliver_skb reference). Own ports 374xx.
set -u
R=/home/free/xg-040g-md/fwdfast_rea
B=$R/work/fwdfast_kmod/realdevice_merge/staging/wp12/pon_campaign/gapfix_integ_20261210_work
D=$R/work/fwdfast_kmod/realdevice_merge/staging/wp12/pon_campaign/slab_rootcause_20261211
KERNEL=$R/work/kernel149/build150slabdiag/arch/arm64/boot/Image.gz
KERNEL_SHA=b65759a474bbc3924749daa7ff907dfd4ac5fa512b03fc675f9ddd792e0f5557
DTB=/home/free/xg-ros/qemu-xg/virt-qemu-2g2c.dtb
DTB_SHA=7c1859f68ea7ea73b70d207f0d8b630ec03554ceec5218d3190d0fdc2e049d14
INITRD=${INITRD:-$D/initrd-boot74-gapfix-fix.cpio}
TAG=slabfix
D2=/tmp/$TAG
mkdir -p "$D2"
LOG=$D2/$TAG-console.log
SOCK=$D2/$TAG-console.sock
MON=$D2/$TAG-monitor.sock
PID=$D2/$TAG-qemu.pid
EARLY=$(python3 -c "import json;print(json.load(open('$B/initrd/initrd-boot74-gapfix.cpio.manifest.json'))['load_early'])")
LATE=$(python3 -c "import json;print(json.load(open('$B/initrd/initrd-boot74-gapfix.cpio.manifest.json'))['load_late'])")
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
    -netdev "user,id=mgmt,net=10.0.2.0/24,host=10.0.2.2,dhcpstart=10.0.2.15,hostfwd=tcp:127.0.0.1:37484-10.0.2.15:22,hostfwd=tcp:127.0.0.1:37492-10.0.2.15:2222,hostfwd=tcp:127.0.0.1:37483-10.0.2.15:23,hostfwd=tcp:127.0.0.1:37480-10.0.2.15:80,hostfwd=tcp:127.0.0.1:37481-10.0.2.15:8291" \
    -device virtio-net-device,netdev=mgmt,mac=52:54:00:12:34:7e \
    -display none -no-reboot -daemonize -pidfile "$PID"
  echo "started $TAG pid=$(cat "$PID") initrd=$(sha256sum "$INITRD" | awk '{print $1}') log=$LOG"
}
stop() {
  if [ -f "$PID" ] && kill -0 "$(cat "$PID")" 2>/dev/null; then
    kill "$(cat "$PID")"; sleep 1
    kill -9 "$(cat "$PID")" 2>/dev/null || true
  fi
  rm -f "$SOCK" "$MON" "$PID"
  echo "stopped $TAG"
}
case "${1:-start}" in
  start) start ;;
  stop) stop ;;
  restart) stop; start ;;
  status) [ -f "$PID" ] && kill -0 "$(cat "$PID")" 2>/dev/null && echo "running pid=$(cat "$PID")" || echo stopped ;;
  *) echo "usage: $0 start|stop|restart|status"; exit 2 ;;
esac
