#!/bin/bash
# SPDX-License-Identifier: GPL-2.0
# QEMU pre-validation for the mesh 0x89f1 re-acceptance kit (Wave 2-B).
#
# Boots the kit initramfs (kernel #147 + official userspace + Boot #51 module
# set + kit members), loads packet_hook/phy_helper/switch and the kit modules
# manually through the guest dbgsh, runs m89f1 in both ABI shapes on the
# synthetic frozen switch port and on a non-switch netdev, captures kprobes
# and dmesg, then stops only this instance.
set -u
Q=/home/free/xg-ros/qemu-xg
S=/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/realdevice_merge/staging/wp12/mesh_89f1
D=$S/qemu
T=$S/transcripts
DBG_PORT=15462
SWITCH_INDEX=7
KEEP=${KEEP:-0}
mkdir -p "$T"
rm -f "$T"/qemu_*.txt "$T"/qemu_*.log

dbg() {
    DBG_PORT=$DBG_PORT DBG_TIMEOUT=${DBG_TIMEOUT:-60} \
        python3 "$S/qemu/m89_dbgsh.py" "$1" 2>&1
}

wait_ready() {
    local n=0 qp
    while [ "$n" -lt 90 ]; do
        qp=$(cat "$D/qemu.pid" 2>/dev/null || true)
        if [ -z "$qp" ] || ! kill -0 "$qp" 2>/dev/null; then
            return 1
        fi
        if DBG_PORT=$DBG_PORT DBG_TIMEOUT=5 \
            python3 "$S/qemu/m89_dbgsh.py" "printf 'M89%s\\n' READY" 2>/dev/null \
            | grep -q M89READY; then
            return 0
        fi
        n=$((n + 1))
        sleep 2
    done
    return 1
}

"$S/qemu/run_m89f1_qemu.sh" start > "$T/qemu_start.txt" 2>&1 || {
    cat "$T/qemu_start.txt"
    exit 1
}

if ! wait_ready; then
    {
        echo "WAIT_READY_FAILED"
        tail -n 120 "$D/console.log" 2>/dev/null
    } > "$T/qemu_boot_wait.txt"
    "$S/qemu/run_m89f1_qemu.sh" stop >/dev/null 2>&1 || true
    echo "BOOT FAILED"; exit 1
fi
echo "guest ready dbg=$DBG_PORT" > "$T/qemu_boot_wait.txt"

dbg "uname -a; cat /proc/version" > "$T/qemu_guest_sysinfo.txt"
dbg "ls -l /ros/packet_hook.ko /ros/phy_helper.ko /ros/switch.ko /ros/m89f1 /ros/m89f1.aarch64 /ros/m89f1_probe.ko /ros/m89f1_qemu.ko" \
    > "$T/qemu_member_paths.txt"

# Load the delivered module subset the switch framework needs, then the kit.
# The official init already loads them via ros.insmod; make this idempotent.
dbg "grep -q '^packet_hook ' /proc/modules || insmod /ros/packet_hook.ko; echo INS_PH=\$?" > "$T/qemu_insmod.txt"
dbg "grep -q '^phy_helper ' /proc/modules || insmod /ros/phy_helper.ko; echo INS_PHY=\$?" >> "$T/qemu_insmod.txt"
dbg "grep -q '^switch ' /proc/modules || insmod /ros/switch.ko; echo INS_SW=\$?" >> "$T/qemu_insmod.txt"
dbg "cat /proc/modules | grep -E '^(packet_hook|phy_helper|switch) '" >> "$T/qemu_insmod.txt"
dbg "grep -E 'switch_port_siocdevprivate|switch_ioctl' /proc/kallsyms" > "$T/qemu_symbols.txt"

dbg "insmod /ros/m89f1_probe.ko; echo INS_PROBE=\$?" > "$T/qemu_probe_load.txt"
dbg "dmesg | grep M89F1 | tail -n 5" >> "$T/qemu_probe_load.txt"
dbg "insmod /ros/m89f1_qemu.ko; echo INS_QEMU=\$?" > "$T/qemu_harness_load.txt"
dbg "dmesg | grep M89F1H | tail -n 5" >> "$T/qemu_harness_load.txt"

PORT=$(dbg "cat /sys/module/m89f1_qemu/parameters/port" | tr -d '\r' | grep -E '^[a-zA-Z0-9_.-]+$' | tail -n 1)
if [ -z "${PORT:-}" ]; then
    PORT=$(sed -n 's/.*M89F1H ready .*port=\([^ ]*\).*/\1/p' "$T/qemu_harness_load.txt" | tail -n 1)
fi
echo "PORT=$PORT" > "$T/qemu_port.txt"
if [ -z "${PORT:-}" ]; then
    {
        echo "PORT_NOT_FOUND"
        cat "$T/qemu_harness_load.txt"
    } >> "$T/qemu_port.txt"
    "$S/qemu/run_m89f1_qemu.sh" stop >/dev/null 2>&1 || true
    echo "HARNESS FAILED"; exit 1
fi

MASTER="switch$SWITCH_INDEX"
{
    dbg "echo PORT_IS_$PORT"
    dbg "ls /sys/class/net"
    # 32-bit ARM static (official daemon ABI: compat ifreq, 0x20 bytes)
    dbg "/ros/m89f1 inline $PORT 0"
    dbg "/ros/m89f1 inline $PORT 1"
    dbg "/ros/m89f1 ptr $PORT"
    dbg "/ros/m89f1 ptr $MASTER"
    # negative control: a netdev without ndo_siocdevprivate
    dbg "/ros/m89f1 inline lo 0"
    dbg "/ros/m89f1 ptr lo"
    # aarch64 static (native ifreq, 0x28 bytes)
    dbg "/ros/m89f1.aarch64 inline $PORT 0"
    dbg "/ros/m89f1.aarch64 inline $PORT 1"
    dbg "/ros/m89f1.aarch64 ptr $PORT"
    dbg "/ros/m89f1.aarch64 ptr $MASTER"
} > "$T/qemu_tool_outputs.txt" 2>&1

dbg "dmesg | grep M89F1 | tail -n 80" > "$T/qemu_dmesg_m89f1.txt"
dbg "dmesg | grep -E 'Oops|BUG:|Kernel panic|Unable to handle|WARNING:' | tail -n 40" \
    > "$T/qemu_crash_scan.txt"
dbg "dmesg | grep -E 'M89F1|switch' | tail -n 120" > "$T/qemu_dmesg_switch.txt"

cp -f "$D/console.log" "$T/qemu_console.log" 2>/dev/null || true
if [ "$KEEP" != "1" ]; then
    "$S/qemu/run_m89f1_qemu.sh" stop > "$T/qemu_stop.txt" 2>&1 || true
fi

python3 "$S/qemu/check_m89f1_results.py" "$T" "$PORT" "$MASTER" "$SWITCH_INDEX" \
    | tee "$T/qemu_result.txt"
