#!/bin/bash
# Own QEMU instance for the skb_bin grow-bounce matrix (never touches the
# AX3 resident QEMU).  Usage: run_skbgrow_qemu.sh new|old
set -u
CASE=${1:-new}
W=/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/realdevice_merge/staging/wp12/pon_campaign/skbbin_grow_bounce_20261211_work
KERNEL=/home/free/xg-040g-md/fwdfast_rea/work/kernel149/build151/arch/arm64/boot/Image.gz
DTB=/home/free/xg-ros/qemu-xg/virt-qemu-2g2c.dtb
INITRD=$W/qemu/initrd-grow-$CASE.cpio
LOG=$W/qemu/console_$CASE.log
SOCK=/tmp/skbgrow/$CASE-console.sock
MON=/tmp/skbgrow/$CASE-monitor.sock
PID=/tmp/skbgrow/$CASE-qemu.pid
BOOTARGS="console=ttyAMA0,115200 ignore_loglevel rdinit=/init panic=-1"

mkdir -p /tmp/skbgrow
rm -f "$LOG" "$SOCK" "$MON" "$PID"
qemu-system-aarch64 -M virt -cpu cortex-a53 -m 2048 -smp 2 \
  -dtb "$DTB" -kernel "$KERNEL" -initrd "$INITRD" -append "$BOOTARGS" \
  -chardev "socket,id=ser0,path=$SOCK,server=on,wait=off,logfile=$LOG" \
  -serial chardev:ser0 -monitor "unix:$MON,server=on,wait=off" \
  -netdev "user,id=mgmt,net=10.0.2.0/24" \
  -device "virtio-net-device,netdev=mgmt,mac=52:54:00:12:34:99,host_mtu=16000" \
  -display none -no-reboot -daemonize -pidfile "$PID"
echo "started $CASE pid=$(cat "$PID") log=$LOG"
for i in $(seq 1 180); do
  if ! kill -0 "$(cat "$PID")" 2>/dev/null; then
    echo "qemu exited after ${i}s"
    rm -f "$SOCK" "$MON"
    exit 0
  fi
  sleep 1
done
echo "TIMEOUT: qemu still running"
kill "$(cat "$PID")" 2>/dev/null
exit 1
