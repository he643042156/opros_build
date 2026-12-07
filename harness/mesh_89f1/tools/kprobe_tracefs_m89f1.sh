#!/bin/sh
# SPDX-License-Identifier: GPL-2.0
# tracefs fallback instrumentation for the mesh 0x89f1 kit (RAM-only).
#
# Proven on this project's 6.18.60 board builds: dynamic kprobe events accept
# the "module:symbol" form for module text symbols, arg fetch via %xN, and a
# filter on the fetched command word.  Use this script when the m89f1_probe.ko
# module cannot be loaded (for example a policy that refuses out-of-tree
# modules); the module remains the primary kit instrumentation.
#
# Usage: kprobe_tracefs_m89f1.sh setup|dump|clear
TR=/sys/kernel/tracing
ACT=${1:-setup}

case "$ACT" in
setup)
    mount -t tracefs nodev "$TR" 2>/dev/null
    [ -w "$TR/kprobe_events" ] || {
        echo "ERROR: $TR/kprobe_events not writable (mount tracefs first)" >&2
        exit 1
    }
    # Never resize buffer_size_kb on the board (Boot #23 OOM lesson).
    echo 0 > "$TR/tracing_on"
    echo > "$TR/kprobe_events"
    # Port ndo_siocdevprivate: (dev, ifr, data, cmd) -> cmd in x3.
    echo 'p:m89p switch:switch_port_siocdevprivate dev=%x0 cmd=%x3 data=%x2' >> "$TR/kprobe_events"
    echo 'cmd == 0x89f1' > "$TR/events/kprobes/m89p/filter"
    echo 'r10:m89pr switch:switch_port_siocdevprivate ret=$retval' >> "$TR/kprobe_events"
    # Master route: switch_ioctl(dev, ifr, cmd) -> cmd in x2.
    echo 'p:m89m switch:switch_ioctl dev=%x0 cmd=%x2' >> "$TR/kprobe_events"
    echo 'cmd == 0x89f1' > "$TR/events/kprobes/m89m/filter"
    echo 'r10:m89mr switch:switch_ioctl ret=$retval' >> "$TR/kprobe_events"
    echo 1 > "$TR/events/kprobes/enable"
    echo 1 > "$TR/tracing_on"
    echo "m89f1 tracefs kprobes enabled (no buffer resize performed)"
    ;;
dump)
    echo 0 > "$TR/tracing_on"
    cat "$TR/trace" | grep -E 'm89p|m89m' | tail -n 80
    ;;
clear)
    echo 0 > "$TR/tracing_on"
    echo 0 > "$TR/events/kprobes/enable" 2>/dev/null
    echo > "$TR/kprobe_events" 2>/dev/null
    echo > "$TR/trace"
    echo "m89f1 tracefs kprobes cleared"
    ;;
*)
    echo "usage: $0 {setup|dump|clear}" >&2
    exit 2
    ;;
esac
