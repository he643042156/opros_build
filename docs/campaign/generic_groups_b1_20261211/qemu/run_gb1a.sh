#!/bin/bash
# Generic groups batch-1 full-stack QEMU A: kernel #152 (build151 Image.gz) + full official userspace initrd (boot74-gapfix).
# Device order: peer, hot, mgmt last -> virtio-mmio reverse assignment makes mgmt eth0 (init's management NIC).
# Own instance: console /tmp/gb1a, SSH 37284 / dbgsh 37292 / telnet 37283 / http 37280 / winbox 37281, hot 37286/37287.
set -u
R=/home/free/xg-040g-md/fwdfast_rea
W=$R/work/generic_groups_b1_20261211
KERNEL=$R/work/kernel149/build151/arch/arm64/boot/Image.gz
KERNEL_SHA=c6f9ccf71ade765cbedec982f59c21faec9722d2916fa8cbf63bcf3d0e970f1f
DTB=/home/free/xg-ros/qemu-xg/virt-qemu-2g2c.dtb
DTB_SHA=7c1859f68ea7ea73b70d207f0d8b630ec03554ceec5218d3190d0fdc2e049d14
INITRD=$R/work/fwdfast_kmod/realdevice_merge/staging/wp12/pon_campaign/gapfix_integ_20261210_work/initrd/initrd-boot74-gapfix.cpio
INITRD_SHA=3f422bfbf375d037281ca29f2ae1e51d47b133ec7296f1a6c7cf7b7ee0ae30d4
MAN=$R/work/fwdfast_kmod/realdevice_merge/staging/wp12/pon_campaign/gapfix_integ_20261210_work/initrd/initrd-boot74-gapfix.cpio.manifest.json
TAG=${TAG:-gb1a}
D=/tmp/$TAG
mkdir -p "$D" "$W/qemu"
LOG=$D/$TAG-console.log
SOCK=$D/$TAG-console.sock
MON=$D/$TAG-monitor.sock
PID=$D/$TAG-qemu.pid
EARLY=$(python3 -c "import json;print(json.load(open('$MAN'))['load_early'])")
LATE=$(python3 -c "import json;print(json.load(open('$MAN'))['load_late'])")
BOOTARGS="console=ttyAMA0,115200 ignore_loglevel rdinit=/init mtdram.total_size=8192 mtdparts=mtdram0:64k(boot),64k(p1),-(p2) ros.elf=/nova/bin/loader ros.keepinit=1 ros.bg=/nova/bin/sstore,/nova/bin/mode,/nova/bin/crossfig,/usr/sbin/pon-launch ros.boardname=xg-040g-md ros.nicup=1 ros.novirtiotest=1 ros.ueventinject=1 ros.norename=1 ros.dbgsh=2222 panic=0 panic_on_warn=0 nf_conntrack.enable_hooks=1 ros.insmod=$EARLY ros.insmodlate=$LATE ros.insmoddelay=1"
start() {
  for x in "$KERNEL:$KERNEL_SHA" "$DTB:$DTB_SHA" "$INITRD:$INITRD_SHA"; do
    p=${x%:*}; h=${x#*:}
    [ "$(sha256sum "$p" | awk '{print $1}')" = "$h" ] || { echo "identity fail $p"; exit 1; }
  done
  rm -f "$LOG" "$SOCK" "$MON" "$PID"
  qemu-system-aarch64 -M virt -cpu cortex-a53 -m 2048 -smp 2 -dtb "$DTB" \
    -kernel "$KERNEL" -initrd "$INITRD" -append "$BOOTARGS" \
    -chardev "socket,id=ser0,path=$SOCK,server=on,wait=off,logfile=$LOG" -serial chardev:ser0 \
    -monitor "unix:$MON,server=on,wait=off" \
    -netdev "socket,id=peer,udp=127.0.0.1:47402,localaddr=127.0.0.1:47401" \
    -device virtio-net-device,netdev=peer,mac=52:54:00:12:34:58 \
    -netdev "user,id=hot,net=10.0.3.0/24,host=10.0.3.2,dhcpstart=10.0.3.15,hostfwd=tcp:127.0.0.1:37286-10.0.3.15:80,hostfwd=tcp:127.0.0.1:37287-10.0.3.15:443" \
    -device virtio-net-device,netdev=hot,mac=52:54:00:12:34:57 \
    -netdev "user,id=mgmt,net=10.0.2.0/24,host=10.0.2.2,dhcpstart=10.0.2.15,hostfwd=tcp:127.0.0.1:37284-10.0.2.15:22,hostfwd=tcp:127.0.0.1:37292-10.0.2.15:2222,hostfwd=tcp:127.0.0.1:37283-10.0.2.15:23,hostfwd=tcp:127.0.0.1:37280-10.0.2.15:80,hostfwd=tcp:127.0.0.1:37281-10.0.2.15:8291" \
    -device virtio-net-device,netdev=mgmt,mac=52:54:00:12:34:56 \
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
