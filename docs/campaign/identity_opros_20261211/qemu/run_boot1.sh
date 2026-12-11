#!/bin/bash
# identity_opros 20261211 boot #1: full-stack QEMU (kernel #149, oam_tab v16 initrd)
# own ports 353xx; raw virtio-blk disk for store extraction; never touches other QEMUs.
set -u
S=/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/realdevice_merge/staging/wp12/pon_campaign
W=$S/identity_opros_20261211
KERNEL=/home/free/xg-040g-md/fwdfast_rea/work/kernel149/build149/arch/arm64/boot/Image.gz
DTB=/home/free/xg-ros/qemu-xg/virt-qemu-2g2c.dtb
INITRD=${INITRD:-$S/oam_tab_20261210_work/qemu/initrd-boot67-fix11-v16.cpio}
TAG=${TAG:-boot1}
INSTMODS=/packet_hook.ko,/phy_helper.ko,/switch.ko,/bridge2.ko,/bridge2_netfilter.ko,/nf_tables.ko,/xt_physdev.ko,/xt_misc.ko,/ebtables.ko,/ebtable_filter.ko,/ebtable_nat.ko,/air_en8811h.ko,/en7581_fp.ko,/portinfo.ko,/ipip.ko
LATEMODS=/sit.ko,/ip6_tunnel.ko,/ip6_gre.ko,/sch_htb.ko,/cls_linear.ko,/cls_fw.ko,/imq.ko
PONMODS=/airoha-pon-frontend-core.ko,/airoha-en7572.ko,/airoha-xpon.ko
BOOTARGS="console=ttyAMA0,115200 ignore_loglevel rdinit=/init mtdram.total_size=8192 mtdparts=mtdram0:64k(boot),64k(p1),-(p2) ros.elf=/nova/bin/loader ros.keepinit=1 ros.bg=/nova/bin/sstore,/nova/bin/mode,/nova/bin/crossfig,/usr/sbin/pon-launch ros.boardname=xg-040g-md ros.nicup=1 ros.novirtiotest=1 ros.ueventinject=1 ros.norename=1 ros.dbgsh=2222 panic=0 panic_on_warn=0 ros.insmod=$INSTMODS ros.insmodlate=$LATEMODS ros.insmoddelay=1 ros.insmodpon=$PONMODS ros.insmodpondelay=45"
LOG=$W/evidence/${TAG}-console.log
SOCK=/tmp/identity_opros/${TAG}-console.sock
MON=/tmp/identity_opros/${TAG}-monitor.sock
PID=$W/qemu/${TAG}-qemu.pid
DISK=$W/evidence/${TAG}-storeout.img
rm -f "$LOG" "$SOCK" "$MON" "$PID" "$DISK"
mkdir -p /tmp/identity_opros
[ -f "$DISK" ] || dd if=/dev/zero of="$DISK" bs=1M count=1 status=none
for x in "$KERNEL:5402b2baef0a377be21e0d56fc92d52a3ca6ef359882dc9f3978b6ee91f651ea" "$DTB:7c1859f68ea7ea73b70d207f0d8b630ec03554ceec5218d3190d0fdc2e049d14"; do
  p=${x%:*}; h=${x#*:}
  [ "$(sha256sum "$p" | awk '{print $1}')" = "$h" ] || { echo "identity fail $p"; exit 1; }
done
{
  echo "initrd=$INITRD"
  echo "initrd_sha256=$(sha256sum "$INITRD" | awk '{print $1}')"
  echo "kernel_sha256=$(sha256sum "$KERNEL" | awk '{print $1}')"
  echo "dtb_sha256=$(sha256sum "$DTB" | awk '{print $1}')"
  echo "disk=$DISK"
  echo "started=$(date -Is)"
} > "$W/evidence/${TAG}-cmd.txt"
qemu-system-aarch64 -M virt -cpu cortex-a53 -m 2048 -smp 2 -dtb "$DTB" -kernel "$KERNEL" -initrd "$INITRD" -append "$BOOTARGS" \
 -chardev "socket,id=ser0,path=$SOCK,server=on,wait=off,logfile=$LOG" -serial chardev:ser0 -monitor "unix:$MON,server=on,wait=off" \
 -netdev "user,id=mgmt,net=10.0.2.0/24,host=10.0.2.2,dhcpstart=10.0.2.15,hostfwd=tcp:127.0.0.1:35384-10.0.2.15:22,hostfwd=tcp:127.0.0.1:35392-10.0.2.15:2222,hostfwd=tcp:127.0.0.1:35383-10.0.2.15:23,hostfwd=tcp:127.0.0.1:35380-10.0.2.15:80,hostfwd=tcp:127.0.0.1:35381-10.0.2.15:8291" \
 -device virtio-net-device,netdev=mgmt,mac=52:54:00:12:34:7b \
 -drive if=none,id=seedout,format=raw,file="$DISK" -device virtio-blk-device,drive=seedout \
 -display none -no-reboot -daemonize -pidfile "$PID"
echo "started $TAG pid=$(cat "$PID")"
