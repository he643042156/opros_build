#!/bin/bash
# SPDX-License-Identifier: GPL-2.0
# Isolated QEMU launcher for the mesh 0x89f1 re-acceptance kit (Wave 2-B).
# Boots kernel #147 (Image.gz 1d9d8c86...) + the Boot #51 k147 initramfs
# (official userspace + delivered modules) + the kit members appended by
# mkinitrd_append.py.  Uses its own directory, sockets and host ports; it only
# ever stops the QEMU instance recorded in its own pidfile.
set -u
Q=/home/free/xg-ros/qemu-xg
K=/home/free/xg-040g-md/fwdfast_rea/ros-kernel/linux-6.18.60-realdev
D=/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/realdevice_merge/staging/wp12/mesh_89f1/qemu
KERNEL=$K/arch/arm64/boot/Image.gz
INITRD=$D/initrd-bootq-m89f1-k147.cpio
DTB=$Q/virt-qemu-2g2c.dtb
BOOTARGS=$Q/bootargs.qemu
KERNEL_SHA=1d9d8c86f71ce388c4511e8d8bf58f4e6eda9c73440a627c724d943cc1dc25a5
DTB_SHA=7c1859f68ea7ea73b70d207f0d8b630ec03554ceec5218d3190d0fdc2e049d14

LOG=$D/console.log
# QEMU UNIX socket paths must be < 108 bytes; keep them under /tmp and unique.
SOCK=/tmp/m89f1-console.sock
FIFO=/tmp/m89f1-serial.in
MON=/tmp/m89f1-monitor.sock
PID=$D/qemu.pid
HOLD=$D/serial-hold.pid
MEM=2048
SMP=2
NET=10.0.2.0/24
NET_HOST=10.0.2.2
DHCPSTART=10.0.2.15
SSH_PORT=10462
DBG_PORT=15462
HTTP_PORT=10460
TELNET_PORT=10463
WIN_PORT=10461

ident() {
    local what=$1 path=$2 want=$3 got
    [ -f "$path" ] || { echo "MISSING $what: $path" >&2; return 1; }
    got=$(sha256sum "$path" | awk '{print $1}')
    if [ "$got" != "$want" ]; then
        echo "IDENTITY MISMATCH $what: $path" >&2
        echo "  expected $want" >&2
        echo "  got      $got" >&2
        return 1
    fi
    echo "id ok: $what $(stat -c %s "$path") B $got"
}

start() {
    mkdir -p "$D"
    ident kernel "$KERNEL" "$KERNEL_SHA" || exit 1
    ident dtb "$DTB" "$DTB_SHA" || exit 1
    [ -f "$INITRD" ] || { echo "MISSING initrd $INITRD" >&2; exit 1; }
    if [ -f "$D/initrd.sha256" ]; then
        ident initrd "$INITRD" "$(cat "$D/initrd.sha256")" || exit 1
    else
        echo "WARN: $D/initrd.sha256 absent; recording current hash" >&2
        sha256sum "$INITRD" | awk '{print $1}' > "$D/initrd.sha256"
    fi
    [ -f "$BOOTARGS" ] || { echo "missing $BOOTARGS" >&2; exit 1; }
    if [ -f "$PID" ] && kill -0 "$(cat "$PID")" 2>/dev/null; then
        echo "already running pid $(cat "$PID")"; exit 0
    fi
    # Only remove our own stale instance.
    pkill -f "qemu-system-aarch64.*$SOCK" 2>/dev/null
    rm -f "$LOG" "$SOCK" "$FIFO" "$MON" "$PID" "$HOLD"

    for p in "$SSH_PORT" "$DBG_PORT" "$HTTP_PORT" "$TELNET_PORT" "$WIN_PORT"; do
        if ss -ltn 2>/dev/null | grep -q ":$p "; then
            echo "PORT CONFLICT: host port $p already listening" >&2
            exit 1
        fi
    done

    local append; append=$(cat "$BOOTARGS")
    # Exact Boot #51 k147 delivered module list, as used by the working
    # QEMU harnesses.  The official userspace does not stay up without it;
    # switch.ko and its dependencies are therefore already loaded when the
    # kit modules are insmod'ed manually later.
    local modlist=/packet_hook.ko,/phy_helper.ko,/switch.ko,/bridge2.ko
    modlist=$modlist,/air_en8811h.ko,/en7581_fp.ko,/xt_misc.ko,/cls_linear.ko
    modlist=$modlist,/cls_fw.ko,/ebtables.ko,/ebtable_filter.ko,/ebtable_nat.ko
    modlist=$modlist,/portinfo.ko,/ipip.ko,/sit.ko,/ip6_tunnel.ko,/ip6_gre.ko
    modlist=$modlist,/sch_htb.ko,/imq.ko
    append="$append ros.insmod=$modlist"
    local fwds="hostfwd=tcp:127.0.0.1:$WIN_PORT-10.0.2.15:8291"
    fwds="$fwds,hostfwd=tcp:127.0.0.1:$TELNET_PORT-10.0.2.15:23"
    fwds="$fwds,hostfwd=tcp:127.0.0.1:$HTTP_PORT-10.0.2.15:80"
    fwds="$fwds,hostfwd=tcp:127.0.0.1:$SSH_PORT-10.0.2.15:22"
    fwds="$fwds,hostfwd=tcp:127.0.0.1:$DBG_PORT-10.0.2.15:2222"

    if ! qemu-system-aarch64 \
        -M virt -cpu cortex-a53 -m "$MEM" -smp "$SMP" \
        -dtb "$DTB" -kernel "$KERNEL" -initrd "$INITRD" -append "$append" \
        -chardev "socket,id=ser0,path=$SOCK,server=on,wait=off,logfile=$LOG" \
        -serial chardev:ser0 -monitor "unix:$MON,server=on,wait=off" \
        -netdev "user,id=mgmt,net=$NET,host=$NET_HOST,dhcpstart=$DHCPSTART,$fwds" \
        -device "virtio-net-device,netdev=mgmt,mac=52:54:00:12:34:56" \
        -display none -no-reboot -daemonize -pidfile "$PID"; then
        echo "QEMU FAILED TO START" >&2
        exit 1
    fi
    sleep 0.5
    if [ ! -f "$PID" ] || ! kill -0 "$(cat "$PID")" 2>/dev/null; then
        echo "QEMU PID MISSING AFTER START" >&2
        exit 1
    fi
    nohup python3 "$Q/serial-hold.py" "$SOCK" "$LOG.hold" "$FIFO" >/dev/null 2>&1 &
    echo $! > "$HOLD"
    echo "started m89f1 qemu pid=$(cat "$PID") log=$LOG"
    echo "  SSH :$SSH_PORT dbgsh :$DBG_PORT REST :$HTTP_PORT telnet :$TELNET_PORT winbox :$WIN_PORT"
}

stop() {
    [ -f "$HOLD" ] && { kill "$(cat "$HOLD")" 2>/dev/null; rm -f "$HOLD"; }
    if [ -f "$PID" ]; then
        kill "$(cat "$PID")" 2>/dev/null; sleep 1; rm -f "$PID"; echo stopped
    else
        pkill -f "qemu-system-aarch64.*$SOCK" 2>/dev/null && echo "stopped by own socket pattern" || echo "not running"
    fi
    rm -f "$SOCK" "$MON" "$FIFO"
}

status() {
    if [ -f "$PID" ] && kill -0 "$(cat "$PID")" 2>/dev/null; then
        echo "RUNNING pid=$(cat "$PID") log=$LOG"
    else
        echo "NOT running"; return 1
    fi
    for p in "$WIN_PORT" "$SSH_PORT" "$TELNET_PORT" "$HTTP_PORT" "$DBG_PORT"; do
        ss -ltn 2>/dev/null | grep -q ":$p " && echo "  listen :$p" || echo "  no listen :$p"
    done
    tail -n 12 "$LOG" 2>/dev/null
}

case "${1:-status}" in
    start) start ;;
    stop) stop ;;
    status) status ;;
    *) echo "usage: $0 {start|stop|status}" >&2; exit 2 ;;
esac
