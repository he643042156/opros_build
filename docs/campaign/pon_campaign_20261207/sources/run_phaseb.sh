#!/bin/bash
# Phase B QEMU harness (own sockets/ports; the permanent AX3 QEMU and the
# board agent's resources are never touched).  The QEMU virt machine has no
# EN7581 device, so this validates packaging, module loading and clean
# userspace failure only; PON hardware semantics stay board-only.
set -u
W=${W:-/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/realdevice_merge/staging/wp12/pon_campaign/phaseb_20261207}
P=$W/qemu
W2=$W

KERNEL=/home/free/xg-040g-md/fwdfast_rea/work/kernel149/build149/arch/arm64/boot/Image.gz
DTB=/home/free/xg-ros/qemu-xg/virt-qemu-2g2c.dtb
INITRD=$W2/fit/initrd-phaseb-pon.cpio
KERNEL_SHA=5402b2baef0a377be21e0d56fc92d52a3ca6ef359882dc9f3978b6ee91f651ea
DTB_SHA=7c1859f68ea7ea73b70d207f0d8b630ec03554ceec5218d3190d0fdc2e049d14
INITRD_SHA=ecc92144849e4e14063c605136bf068a11778eeb6614bcbd7e47d5c1e4a59cf2

INSTMODS=/packet_hook.ko,/phy_helper.ko,/switch.ko,/bridge2.ko,/bridge2_netfilter.ko,/nf_tables.ko,/xt_physdev.ko,/xt_misc.ko,/ebtables.ko,/ebtable_filter.ko,/ebtable_nat.ko,/air_en8811h.ko,/en7581_fp.ko,/portinfo.ko,/ipip.ko
LATEMODS=/sit.ko,/ip6_tunnel.ko,/ip6_gre.ko,/sch_htb.ko,/cls_linear.ko,/cls_fw.ko,/imq.ko
PONMODS=/airoha-pon-frontend-core.ko,/airoha-en7572.ko,/airoha-xpon.ko

BOOTARGS="console=ttyAMA0,115200 ignore_loglevel rdinit=/init mtdram.total_size=8192 mtdparts=mtdram0:64k(boot),64k(p1),-(p2) ros.elf=/nova/bin/loader ros.keepinit=1 ros.bg=/nova/bin/sstore,/nova/bin/mode,/nova/bin/crossfig,/usr/sbin/pon-launch ros.boardname=xg-040g-md ros.nicup=1 ros.novirtiotest=1 ros.norename=1 ros.ueventinject=1 ros.dbgsh=27932 panic=0 panic_on_warn=0 ros.insmod=$INSTMODS ros.insmodlate=$LATEMODS ros.insmoddelay=1 ros.insmodpon=$PONMODS ros.insmodpondelay=45"

LOG=$P/console.log
SOCK=/tmp/pb6-console.sock
MON=/tmp/pb6-monitor.sock
PID=$P/qemu.pid
SSH_PORT=27984
DBG_PORT=27932
HTTP_PORT=27980
TELNET_PORT=27983
WIN_PORT=27981

ident() { local what=$1 path=$2 want=$3 got; [ -f "$path" ] || { echo MISSING $what; return 1; }; got=$(sha256sum "$path"|awk '{print $1}'); [ "$got" = "$want" ] || { echo "IDENTITY MISMATCH $what: $got != $want"; return 1; }; echo "id ok: $what $(stat -c %s "$path") B $got"; }
mkdir -p "$P"; rm -f "$LOG" "$SOCK" "$MON" "$PID"
ident kernel "$KERNEL" "$KERNEL_SHA" || exit 1
ident dtb "$DTB" "$DTB_SHA" || exit 1
ident initrd "$INITRD" "$INITRD_SHA" || exit 1
g=10.0.2.15
fwds="hostfwd=tcp:127.0.0.1:$WIN_PORT-$g:8291"
fwds="$fwds,hostfwd=tcp:127.0.0.1:$TELNET_PORT-$g:23"
fwds="$fwds,hostfwd=tcp:127.0.0.1:$HTTP_PORT-$g:80"
fwds="$fwds,hostfwd=tcp:127.0.0.1:$SSH_PORT-$g:22"
fwds="$fwds,hostfwd=tcp:127.0.0.1:$DBG_PORT-$g:$DBG_PORT"
qemu-system-aarch64 -M virt -cpu cortex-a53 -m 2048 -smp 2 \
  -dtb "$DTB" -kernel "$KERNEL" -initrd "$INITRD" -append "$BOOTARGS" \
  -chardev "socket,id=ser0,path=$SOCK,server=on,wait=off,logfile=$LOG" \
  -serial chardev:ser0 -monitor "unix:$MON,server=on,wait=off" \
  -netdev "user,id=mgmt,net=10.0.2.0/24,host=10.0.2.2,dhcpstart=10.0.2.15,$fwds" \
  -device "virtio-net-device,netdev=mgmt,mac=52:54:00:12:34:77" \
  -display none -no-reboot -daemonize -pidfile "$PID"
sleep 0.5
echo "started pid=$(cat $PID) initrd=$INITRD sha=$INITRD_SHA dbg=:$DBG_PORT"
