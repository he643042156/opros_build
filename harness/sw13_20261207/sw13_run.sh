#!/bin/bash
# SW-13 isolated QEMU launcher (own scratch dir, own ports/sockets).
# Two sequential instances share the same ports/socket dir:
#   start reverted -> boots initrd-boot52-k147-sw13-revert.cpio (.mem 77810ccc)
#   start control  -> boots stock boot52 initrd (.mem 5a566ab8)
# Kernel #147 (1d9d8c86...) is fixed; the only intended variable is the .mem.
set -u
Q=/home/free/xg-ros/qemu-xg
P=${P:-$Q/sw13-20261207}
S=/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/realdevice_merge/staging/wp12
K=/home/free/xg-040g-md/fwdfast_rea/ros-kernel/linux-6.18.60-realdev
KERNEL=$K/arch/arm64/boot/Image.gz
DTB=$Q/virt-qemu-2g2c.dtb
KERNEL_SHA=1d9d8c86f71ce388c4511e8d8bf58f4e6eda9c73440a627c724d943cc1dc25a5
DTB_SHA=7c1859f68ea7ea73b70d207f0d8b630ec03554ceec5218d3190d0fdc2e049d14
REV_INITRD=$S/sw13_20261207/initrd-boot52-k147-sw13-revert.cpio
REV_SHA=8c908c3208b3190679f30a0d08a3c7dc78403d51c9f599f2a2b265c2575875b9
CTL_INITRD=$S/board34_wp12c52/build/initrd-boot52-k147-ovpnfix-r13.cpio
CTL_SHA=a1e80016912f03b0e9bb8a080f1d5bf80939a91935428e9589b02ecbf61a0921
BOOTARGS="console=ttyAMA0,115200 ignore_loglevel rdinit=/init mtdram.total_size=8192 mtdparts=mtdram0:64k(boot),64k(p1),-(p2) ros.elf=/nova/bin/loader ros.keepinit=1 ros.bg=/nova/bin/sstore,/nova/bin/mode,/nova/bin/crossfig ros.boardname=xg-040g-md ros.nicup=1 ros.novirtiotest=1 ros.norename=1 ros.ueventinject=1 ros.dbgsh=2222 panic=0 panic_on_warn=0 ros.insmod=/packet_hook.ko,/phy_helper.ko,/switch.ko,/bridge2.ko,/air_en8811h.ko,/en7581_fp.ko,/xt_misc.ko,/cls_linear.ko,/cls_fw.ko,/ebtables.ko,/ebtable_filter.ko,/ebtable_nat.ko,/portinfo.ko,/ipip.ko,/sit.ko,/ip6_tunnel.ko,/ip6_gre.ko,/sch_htb.ko,/imq.ko"
LOG=$P/console.log; SOCK=$P/console.sock; MON=$P/monitor.sock; PID=$P/qemu.pid
MEM=2048; SMP=2
NET=10.0.2.0/24; NET_HOST=10.0.2.2; DHCPSTART=10.0.2.15
SSH_PORT=${SSH_PORT:-19884}; DBG_PORT=${DBG_PORT:-19822}
HTTP_PORT=${HTTP_PORT:-19880}; TELNET_PORT=${TELNET_PORT:-19883}
WIN_PORT=${WIN_PORT:-19881}
ident() {
    local what=$1 path=$2 want=$3 got
    [ -f "$path" ] || { echo "MISSING $what: $path" >&2; return 1; }
    got=$(sha256sum "$path" | awk '{print $1}')
    if [ "$got" != "$want" ]; then
        echo "IDENTITY MISMATCH $what: $path" >&2
        echo "  expected $want" >&2; echo "  got      $got" >&2; return 1
    fi
    echo "id ok: $what $(stat -c %s "$path") B $got"
}
start() {
    local mode=$1 INITRD INITRD_SHA
    case "$mode" in
        reverted) INITRD=$REV_INITRD; INITRD_SHA=$REV_SHA ;;
        control)  INITRD=$CTL_INITRD; INITRD_SHA=$CTL_SHA ;;
        *) echo "usage: $0 start {reverted|control}|stop|status" >&2; exit 2 ;;
    esac
    mkdir -p "$P"
    ident kernel "$KERNEL" "$KERNEL_SHA" || exit 1
    ident initrd "$INITRD" "$INITRD_SHA" || exit 1
    ident dtb "$DTB" "$DTB_SHA" || exit 1
    if [ -f "$PID" ] && kill -0 "$(cat "$PID")" 2>/dev/null; then
        echo "already running pid $(cat "$PID")"; exit 0
    fi
    pkill -f "qemu-system-aarch64.*$SOCK" 2>/dev/null
    rm -f "$LOG" "$SOCK" "$MON" "$PID"
    local g=10.0.2.15
    local fwds="hostfwd=tcp:127.0.0.1:$WIN_PORT-$g:8291"
    fwds="$fwds,hostfwd=tcp:127.0.0.1:$TELNET_PORT-$g:23"
    fwds="$fwds,hostfwd=tcp:127.0.0.1:$HTTP_PORT-$g:80"
    fwds="$fwds,hostfwd=tcp:127.0.0.1:$SSH_PORT-$g:22"
    fwds="$fwds,hostfwd=tcp:127.0.0.1:$DBG_PORT-$g:2222"
    qemu-system-aarch64 \
        -M virt -cpu cortex-a53 -m "$MEM" -smp "$SMP" \
        -dtb "$DTB" -kernel "$KERNEL" -initrd "$INITRD" -append "$BOOTARGS" \
        -chardev "socket,id=ser0,path=$SOCK,server=on,wait=off,logfile=$LOG" \
        -serial chardev:ser0 -monitor "unix:$MON,server=on,wait=off" \
        -netdev "user,id=mgmt,net=$NET,host=$NET_HOST,dhcpstart=$DHCPSTART,$fwds" \
        -device "virtio-net-device,netdev=mgmt,mac=52:54:00:12:34:57" \
        -display none -no-reboot -daemonize -pidfile "$PID"
    sleep 0.5
    echo "started sw13 qemu ($mode) pid=$(cat "$PID") log=$LOG"
    echo "  initrd=$INITRD sha256=$INITRD_SHA"
    echo "  SSH :$SSH_PORT dbgsh :$DBG_PORT REST :$HTTP_PORT telnet :$TELNET_PORT winbox :$WIN_PORT"
}
stop() {
    if [ -f "$PID" ]; then
        kill "$(cat "$PID")" 2>/dev/null; sleep 1; rm -f "$PID"; echo stopped
    else
        pkill -f "qemu-system-aarch64.*$SOCK" 2>/dev/null && echo "stopped by pattern" || echo "not running"
    fi
    rm -f "$SOCK" "$MON"
}
status() {
    if [ -f "$PID" ] && kill -0 "$(cat "$PID")" 2>/dev/null; then
        echo "RUNNING pid=$(cat "$PID") log=$LOG"
    else
        echo "NOT running"; return 1
    fi
}
case "${1:-status}" in
    start) start "${2:-reverted}" ;;
    stop) stop ;;
    status) status ;;
    *) echo "usage: $0 start {reverted|control}|stop|status" >&2; exit 2 ;;
esac
