#!/bin/bash
set -u
W=/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/realdevice_merge/staging/wp12/pon_campaign/pkthook_consume_20261211
KERNEL=/home/free/xg-040g-md/fwdfast_rea/work/kernel149/build151/arch/arm64/boot/Image.gz
DTB=/home/free/xg-ros/qemu-xg/virt-qemu-2g2c.dtb
INITRD=$W/qemu/initrd-grow-consume.cpio
LOG=$W/qemu/console-grow-consume.log
SOCK=/tmp/pkthook_grow/console.sock
MON=/tmp/pkthook_grow/monitor.sock
PID=/tmp/pkthook_grow/qemu.pid
mkdir -p /tmp/pkthook_grow
rm -f "$LOG" "$SOCK" "$MON" "$PID"
qemu-system-aarch64 -M virt -cpu cortex-a53 -m 2048 -smp 2 \
  -dtb "$DTB" -kernel "$KERNEL" -initrd "$INITRD" -append "console=ttyAMA0,115200 ignore_loglevel rdinit=/init panic=-1" \
  -chardev "socket,id=ser0,path=$SOCK,server=on,wait=off,logfile=$LOG" \
  -serial chardev:ser0 -monitor "unix:$MON,server=on,wait=off" \
  -netdev "user,id=mgmt,net=10.0.2.0/24" \
  -device "virtio-net-device,netdev=mgmt,mac=52:54:00:12:34:98,host_mtu=16000" \
  -display none -no-reboot -daemonize -pidfile "$PID"
for i in $(seq 1 120); do
  if ! kill -0 "$(cat "$PID")" 2>/dev/null; then echo "qemu exited after ${i}s"; exit 0; fi
  sleep 1
done
echo TIMEOUT; kill "$(cat "$PID")" 2>/dev/null; exit 1
