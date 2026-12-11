#!/bin/bash
# trafficgen SET_PORT wave QEMU instance (kernel #153 + official CLI).
# Usage: run_setport_qemu.sh <tag> start|stop|status [initrd]
set -u
W=/home/free/xg-040g-md/fwdfast_rea/work/pon_campaign/trafficgen_setport_20261211/qemu
TAG=${1:?tag}
ACTION=${2:-start}
INITRD=${3:-$W/initrd-setport.cpio}
KERNEL=${KERNEL:-$W/Image.gz-153}
LOG=$W/console_$TAG.log; SOCK=$W/serial_$TAG.sock; MON=$W/monitor_$TAG.sock; PID=$W/qemu_$TAG.pid
SSH_PORT=${SSH_PORT:-22671}; DBG_PORT=${DBG_PORT:-22672}; WIN_PORT=${WIN_PORT:-22673}; HTTP_PORT=${HTTP_PORT:-22674}
INSMOD=${INSMOD:-/lib/modules/6.18.60/packet_hook.ko}
EXTRA=${EXTRA:-ros.flashdisk=1}
start() {
  [ -f "$PID" ] && kill -0 "$(cat "$PID")" 2>/dev/null && { echo "already running pid $(cat "$PID")"; return 0; }
  rm -f "$LOG" "$SOCK" "$MON" "$PID"
  local append; append=$(cat "$W/bootargs.qemu")
  append="$append ros.insmod=$INSMOD $EXTRA"
  qemu-system-aarch64 \
    -M virt -cpu cortex-a53 -m 2048 -smp 2 \
    -dtb "$W/virt-qemu-2g2c.dtb" -kernel "$KERNEL" -initrd "$INITRD" -append "$append" \
    -drive "if=none,id=fd0,format=raw,file=$W/flashdisk.img" -device "virtio-blk-device,drive=fd0" \
    -chardev "socket,id=ser0,path=$SOCK,server=on,wait=off,logfile=$LOG" \
    -serial chardev:ser0 -monitor "unix:$MON,server=on,wait=off" \
    -netdev "user,id=mgmt,net=10.0.2.0/24,host=10.0.2.2,dhcpstart=10.0.2.15,hostfwd=tcp:127.0.0.1:$SSH_PORT-10.0.2.15:22,hostfwd=tcp:127.0.0.1:$DBG_PORT-10.0.2.15:2222,hostfwd=tcp:127.0.0.1:$WIN_PORT-10.0.2.15:8291,hostfwd=tcp:127.0.0.1:$HTTP_PORT-10.0.2.15:80" \
    -device "virtio-net-device,netdev=mgmt,mac=52:54:00:12:34:56" \
    -display none -no-reboot -daemonize -pidfile "$PID"
  echo "started tag=$TAG pid=$(cat "$PID") ssh=$SSH_PORT dbgsh=$DBG_PORT"
  echo "kernel=$(sha256sum "$KERNEL" | awk '{print $1}')"
  echo "initrd=$(sha256sum "$INITRD" | awk '{print $1}')"
  echo "append=$append"
}
stop() { [ -f "$PID" ] && { kill "$(cat "$PID")" 2>/dev/null; sleep 1; rm -f "$PID"; }; rm -f "$SOCK" "$MON"; echo "stopped $TAG"; }
status() { [ -f "$PID" ] && kill -0 "$(cat "$PID")" 2>/dev/null && { echo "RUNNING pid=$(cat "$PID")"; tail -n 8 "$LOG" 2>/dev/null; } || { echo "NOT running"; tail -30 "$LOG" 2>/dev/null; }; }
case "$ACTION" in start) start;; stop) stop;; status) status;; esac
