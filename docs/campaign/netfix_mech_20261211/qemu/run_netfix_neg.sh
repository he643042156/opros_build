#!/bin/bash
# XG040G-NETFIX-MECH full-stack QEMU: kernel #153 + netfix initrd (official
# 7.26beta7 userspace, chrooted loader).  Own instance/ports, no board ops.
set -u
R=/home/free/xg-040g-md/fwdfast_rea
V=$R/work/fwdfast_kmod/realdevice_merge/staging/wp12/pon_campaign/netfix_mech_20261211
KERNEL=$R/work/kernel149/build152/arch/arm64/boot/Image.gz
KERNEL_SHA=c898f2708ffc36f0dbc771f2bbb960f26c48ba77b712b3fa48f087ba4c5f3821
INITRD=/tmp/b84fit/initrd-boot84-vlanmfc.cpio
INITRD_SHA=b26895c706f12da296b5bc024a8b494c565395ebd11a858d4ad775f06673d464
DTB=/home/free/xg-ros/qemu-xg/virt-qemu-2g2c.dtb
DTB_SHA=7c1859f68ea7ea73b70d207f0d8b630ec03554ceec5218d3190d0fdc2e049d14
TAG=${TAG:-netfixneg}
D=/tmp/$TAG
mkdir -p "$D" "$V/qemu"
LOG=$D/console.log; SOCK=$D/console.sock; MON=$D/monitor.sock; PID=$D/qemu.pid
EARLY=/1,/2,/3,/4,/5,/6,/7,/8,/9,/10,/11,/12,/13,/14,/15,/16,/17,/18,/19,/20,/21,/22,/23,/24,/25,/26,/27,/28,/29,/30,/31,/32
LATE=/33,/34,/35,/36,/37,/38,/39,/40,/41,/42,/43,/44,/45,/46,/47,/48,/49,/50,/51,/52,/53,/54,/55,/56,/57,/58,/59,/60
BOOTARGS="console=ttyAMA0,115200 ignore_loglevel rdinit=/init mtdram.total_size=8192 mtdparts=mtdram0:64k(boot),64k(p1),-(p2) ros.elf=/nova/bin/loader ros.keepinit=1 ros.bg=/nova/bin/sstore,/nova/bin/mode,/nova/bin/crossfig ros.boardname=xg-040g-md ros.nicup=1 ros.novirtiotest=1 ros.norename=1 ros.ueventinject=1 ros.dbgsh=2222 panic=0 panic_on_warn=0 nf_conntrack.enable_hooks=1 ros.insmod=$EARLY ros.insmodlate=$LATE ros.insmoddelay=1"
SSH_PORT=${SSH_PORT:-37584}; DBG_PORT=${DBG_PORT:-37592}; TELNET_PORT=${TELNET_PORT:-37583}
HTTP_PORT=${HTTP_PORT:-37580}; WIN_PORT=${WIN_PORT:-37581}
ident() {
    local what=$1 path=$2 want=$3 got
    [ -f "$path" ] || { echo "MISSING $what: $path" >&2; return 1; }
    got=$(sha256sum "$path" | awk '{print $1}')
    [ "$got" = "$want" ] || { echo "IDENTITY MISMATCH $what $path want=$want got=$got" >&2; return 1; }
    echo "id ok: $what $(stat -c %s "$path") B $got"
}
start() {
    ident kernel "$KERNEL" "$KERNEL_SHA" || exit 1
    ident initrd "$INITRD" "$INITRD_SHA" || exit 1
    ident dtb "$DTB" "$DTB_SHA" || exit 1
    if [ -f "$PID" ] && kill -0 "$(cat "$PID")" 2>/dev/null; then echo "already running pid $(cat "$PID")"; exit 0; fi
    rm -f "$LOG" "$SOCK" "$MON" "$PID"
    qemu-system-aarch64 -M virt -cpu cortex-a53 -m 2048 -smp 2 -dtb "$DTB" \
        -kernel "$KERNEL" -initrd "$INITRD" -append "$BOOTARGS" \
        -chardev "socket,id=ser0,path=$SOCK,server=on,wait=off,logfile=$LOG" -serial chardev:ser0 \
        -monitor "unix:$MON,server=on,wait=off" \
        -netdev "user,id=mgmt,net=10.0.2.0/24,host=10.0.2.2,dhcpstart=10.0.2.15,hostfwd=tcp:127.0.0.1:$SSH_PORT-10.0.2.15:22,hostfwd=tcp:127.0.0.1:$DBG_PORT-10.0.2.15:2222,hostfwd=tcp:127.0.0.1:$TELNET_PORT-10.0.2.15:23,hostfwd=tcp:127.0.0.1:$HTTP_PORT-10.0.2.15:80,hostfwd=tcp:127.0.0.1:$WIN_PORT-10.0.2.15:8291" \
        -device virtio-net-device,netdev=mgmt,mac=52:54:00:12:34:56 \
        -display none -no-reboot -daemonize -pidfile "$PID"
    echo "started $TAG pid=$(cat "$PID") log=$LOG"
    echo "  ssh 127.0.0.1:$SSH_PORT  dbgsh 127.0.0.1:$DBG_PORT  telnet $TELNET_PORT  http $HTTP_PORT  winbox $WIN_PORT"
}
stop() {
    if [ -f "$PID" ]; then kill "$(cat "$PID")" 2>/dev/null; sleep 1; kill -9 "$(cat "$PID")" 2>/dev/null; rm -f "$PID"; fi
    rm -f "$SOCK" "$MON"; echo "stopped $TAG"
}
case "${1:-start}" in
    start) start ;;
    stop) stop ;;
    status) [ -f "$PID" ] && kill -0 "$(cat "$PID")" 2>/dev/null && echo "running pid=$(cat "$PID")" || echo stopped ;;
    *) echo "usage: $0 start|stop|status" >&2; exit 2 ;;
esac
