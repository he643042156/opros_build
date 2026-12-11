#!/bin/bash
set -u
W=/home/free/xg-040g-md/fwdfast_rea/work/pon_campaign/netfix_vendor_20261211/qemu
TAG=${1:-main}
KERNEL=${KERNEL:-$W/Image.gz-153l2mtu}
INITRD=${INITRD:-$W/initrd-netfix2.cpio}
LOG=$W/console_$TAG.log; SOCK=$W/serial_$TAG.sock; MON=$W/monitor_$TAG.sock; PID=$W/qemu_$TAG.pid
SSH_PORT=${SSH_PORT:-22841}; DBG_PORT=${DBG_PORT:-22842}; WIN_PORT=${WIN_PORT:-22843}; HTTP_PORT=${HTTP_PORT:-22844}
start() {
  [ -f "$PID" ] && kill -0 "$(cat "$PID")" 2>/dev/null && { echo "already running pid $(cat "$PID")"; return 0; }
  rm -f "$LOG" "$SOCK" "$MON" "$PID"
  local append; append=$(cat "$W/bootargs.qemu")
  append="$append ros.insmod=${INSMOD:-packet_hook.ko}"
  qemu-system-aarch64 \
    -M virt -cpu cortex-a53 -m 2048 -smp 2 \
    -dtb "$W/virt-qemu-2g2c.dtb" -kernel "$KERNEL" -initrd "$INITRD" -append "$append" \
    -chardev "socket,id=ser0,path=$SOCK,server=on,wait=off,logfile=$LOG" \
    -serial chardev:ser0 -monitor "unix:$MON,server=on,wait=off" \
    -netdev "user,id=mgmt,net=10.0.2.0/24,host=10.0.2.2,dhcpstart=10.0.2.15,hostfwd=tcp:127.0.0.1:$SSH_PORT-10.0.2.15:22,hostfwd=tcp:127.0.0.1:$DBG_PORT-10.0.2.15:2222,hostfwd=tcp:127.0.0.1:$WIN_PORT-10.0.2.15:8291,hostfwd=tcp:127.0.0.1:$HTTP_PORT-10.0.2.15:80" \
    -device "virtio-net-device,netdev=mgmt,mac=52:54:00:12:34:57" \
    -display none -no-reboot -daemonize -pidfile "$PID"
  echo "started pid=$(cat "$PID") ssh=$SSH_PORT dbgsh=$DBG_PORT log=$LOG"
}
stop(){ [ -f "$PID" ] && { kill "$(cat "$PID")" 2>/dev/null; sleep 1; rm -f "$PID"; }; rm -f "$SOCK" "$MON"; echo stopped; }
status(){ [ -f "$PID" ] && kill -0 "$(cat "$PID")" 2>/dev/null && { echo "RUNNING pid=$(cat "$PID")"; tail -n 6 "$LOG" 2>/dev/null; } || { echo "NOT running"; tail -20 "$LOG" 2>/dev/null; }; }
case "${2:-start}" in start) start;; stop) stop;; status) status;; esac
