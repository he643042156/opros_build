#!/bin/bash
# W16-B trace A/B instance (same kernel/DTB; own ports 37xxx).
set -u
R=/home/free/xg-040g-md/fwdfast_rea
W=$R/work/fwdfast_kmod/realdevice_merge/staging/wp12/pon_campaign/winbox_impl_20261210_work
KERNEL=$R/work/kernel149/build149/arch/arm64/boot/Image.gz
DTB=/home/free/xg-ros/qemu-xg/virt-qemu-2g2c.dtb
INITRD=$1
TAG=$2
INST=/packet_hook.ko,/phy_helper.ko,/switch.ko,/bridge2.ko,/bridge2_netfilter.ko,/nf_tables.ko,/xt_physdev.ko,/xt_misc.ko,/ebtables.ko,/ebtable_filter.ko,/ebtable_nat.ko,/air_en8811h.ko,/en7581_fp.ko,/portinfo.ko,/ipip.ko
LATE=/sit.ko,/ip6_tunnel.ko,/ip6_gre.ko,/sch_htb.ko,/cls_linear.ko,/cls_fw.ko,/imq.ko
PON=/airoha-pon-frontend-core.ko,/airoha-en7572.ko,/airoha-xpon.ko
BOOTARGS="console=ttyAMA0,115200 ignore_loglevel rdinit=/init mtdram.total_size=8192 mtdparts=mtdram0:64k(boot),64k(p1),-(p2) ros.elf=/nova/bin/loader ros.keepinit=1 ros.bg=/nova/bin/sstore,/nova/bin/mode,/nova/bin/crossfig,/usr/sbin/pon-launch ros.boardname=xg-040g-md ros.nicup=1 ros.novirtiotest=1 ros.ueventinject=1 ros.norename=1 ros.dbgsh=2222 panic=0 panic_on_warn=0 ros.insmod=$INST ros.insmodlate=$LATE ros.insmoddelay=1 ros.insmodpon=$PON ros.insmodpondelay=45"
D=/tmp/w16b
mkdir -p $D
LOG=$D/$TAG-console.log
SOCK=$D/$TAG-console.sock
MON=$D/$TAG-monitor.sock
PID=$D/$TAG-qemu.pid
rm -f "$LOG" "$SOCK" "$MON" "$PID"
qemu-system-aarch64 -M virt -cpu cortex-a53 -m 2048 -smp 2 -dtb "$DTB" -kernel "$KERNEL" -initrd "$INITRD" -append "$BOOTARGS" \
 -chardev "socket,id=ser0,path=$SOCK,server=on,wait=off,logfile=$LOG" -serial chardev:ser0 -monitor "unix:$MON,server=on,wait=off" \
 -netdev "user,id=mgmt,net=10.0.2.0/24,host=10.0.2.2,dhcpstart=10.0.2.15,hostfwd=tcp:127.0.0.1:37984-10.0.2.15:22,hostfwd=tcp:127.0.0.1:37992-10.0.2.15:2222,hostfwd=tcp:127.0.0.1:37983-10.0.2.15:23,hostfwd=tcp:127.0.0.1:37980-10.0.2.15:80,hostfwd=tcp:127.0.0.1:37981-10.0.2.15:8291" \
 -device virtio-net-device,netdev=mgmt,mac=52:54:00:12:34:7c \
 -display none -no-reboot -daemonize -pidfile "$PID"
echo "started $TAG pid=$(cat "$PID") initrd=$INITRD"
