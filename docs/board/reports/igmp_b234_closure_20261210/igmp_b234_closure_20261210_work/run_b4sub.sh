#!/bin/bash
# B4 sub-test: does the official daemon subscribe to group 34 when the bridge has a switch port?
set -u
W=/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/realdevice_merge/staging/wp12/pon_campaign/igmp_b234_closure_20261210_work
RS=/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/realdevice_merge/staging/wp12/pon_campaign/final_acceptance_20261210_work/roscli.sh
DB=/home/free/xg-040g-md/bin/xg_dbgsh.py
BOARD=192.168.50.136
cd /home/free/xg-040g-md/fwdfast_rea
exec 9>>work/cli_test_726/.lock
if ! flock -n 9; then echo "RESULT LOCK_BUSY"; exit 8; fi
echo "LOCK_HELD $(date -u +%FT%TZ) RUN=b4sub"
CLEANED=0
TRACE_PRE=unknown
R(){ local cmd="$*" rc out attempt; for attempt in 1 2 3 4 5; do echo "### $(date -u +%FT%TZ) CMD: $cmd"; out=$(timeout 40 "$RS" "$cmd" 2>&1); rc=$?; printf '%s\n' "$out"; echo "### rc=$rc"; if [ "$rc" -ne 5 ]; then sleep 1; return 0; fi; sleep 3; done; echo "### R_FAILED_AUTH: $cmd"; return 5; }
D(){ echo "### $(date -u +%FT%TZ) DBGSH: $*"; python3 "$DB" --timeout "${DBGSH_TIMEOUT:-20}" "$*" 2>&1; echo "### dbgsh-rc=$?"; }
NLS(){ local tag=$1; D "echo NLS_$tag; echo -n TOTAL_NLS=; grep -c 'nls:' /sys/kernel/tracing/trace; echo -n G34_HITS=; grep -c 'val=0x22' /sys/kernel/tracing/trace; echo LINES; grep -E 'nls:|nlsr:' /sys/kernel/tracing/trace | tail -30"; }
cleanup(){
  [ "$CLEANED" = "1" ] && return
  CLEANED=1
  echo "===== CLEANUP $(date -u +%FT%TZ) ====="
  D 'echo 0 > /sys/kernel/tracing/tracing_on 2>/dev/null; echo 0 > /sys/kernel/tracing/events/kprobes/enable 2>/dev/null; echo > /sys/kernel/tracing/kprobe_events 2>/dev/null; echo KPROBE_CLEARED'
  if [ "$TRACE_PRE" = "0" ]; then D 'umount /sys/kernel/tracing 2>/dev/null; echo UMOUNT_RC=$?; echo -n TRACEFS_MOUNTS_AFTER=; grep -c "/sys/kernel/tracing" /proc/mounts 2>/dev/null || echo 0'; fi
  R '/interface bridge port remove [find bridge=br-igmp]'
  R '/interface bridge remove [find name=br-igmp]'
}
abort(){ echo "RESULT ABORT: $*"; cleanup; exit "${2:-1}"; }
trap 'cleanup' EXIT
echo "===== PREFLIGHT $(date -u +%FT%TZ) ====="
ping -c 3 -W 2 -q "$BOARD" | tail -2
R '/interface bridge print'
echo "===== TRACE SETUP $(date -u +%FT%TZ) ====="
TRACE_PRE=$(python3 "$DB" --timeout 15 'grep -c "/sys/kernel/tracing" /proc/mounts' 2>/dev/null | tr -d '\r' | tail -1)
echo "TRACE_PRE_MOUNTED=$TRACE_PRE"
D 'mount -t tracefs nodev /sys/kernel/tracing 2>/dev/null; echo 0 > /sys/kernel/tracing/tracing_on; echo 0 > /sys/kernel/tracing/events/kprobes/enable 2>/dev/null; echo > /sys/kernel/tracing/kprobe_events 2>/dev/null; echo "p:ksan vfs_read" >> /sys/kernel/tracing/kprobe_events; echo 1 > /sys/kernel/tracing/events/kprobes/enable; echo 1 > /sys/kernel/tracing/tracing_on; echo > /sys/kernel/tracing/trace; cat /proc/version >/dev/null; echo 0 > /sys/kernel/tracing/tracing_on; echo -n SANITY_HITS=; grep -c ksan: /sys/kernel/tracing/trace; echo 0 > /sys/kernel/tracing/events/kprobes/enable; echo > /sys/kernel/tracing/kprobe_events; echo "p:nls netlink_setsockopt opt=%x2 val=+0(%x3):u32" >> /sys/kernel/tracing/kprobe_events 2>/dev/null; echo "r:nlsr netlink_setsockopt ret=\$retval" >> /sys/kernel/tracing/kprobe_events 2>/dev/null; echo 1 > /sys/kernel/tracing/events/kprobes/enable; echo -n EN=; cat /sys/kernel/tracing/events/kprobes/enable; echo 1 > /sys/kernel/tracing/tracing_on; echo > /sys/kernel/tracing/trace; echo TRACE_READY; cat /sys/kernel/tracing/kprobe_events'
sleep 1
NLS BEFORE
echo "===== BRIDGE WITH SWITCH PORT lan3 $(date -u +%FT%TZ) ====="
R '/interface bridge add name=br-igmp igmp-snooping=yes protocol-mode=none'
R '/interface bridge port add bridge=br-igmp interface=lan3'
sleep 6
R '/interface bridge print detail'
R '/interface bridge port print detail'
D 'B2=$(pidof bridge2); echo B2PID=$B2'
NLS AFTER_LAN3
echo "===== BRIDGE WITH lan3+ether3 $(date -u +%FT%TZ) ====="
R '/interface bridge port add bridge=br-igmp interface=ether3'
sleep 5
R '/interface bridge port print detail'
NLS AFTER_ETHER3
sleep 4
NLS FINAL
echo "===== CLEANUP PHASE $(date -u +%FT%TZ) ====="
cleanup
D 'echo POST_CLEANUP; ps w | grep -E "nova/bin/(bridge2|net)" | grep -v grep; ls -d /sys/class/net/br* 2>/dev/null; echo NONE'
R '/interface bridge print'
R '/ip address print'
R '/system resource print'
ping -c 3 -W 2 -q "$BOARD" | tail -2
echo "RESULT B4SUB_DONE $(date -u +%FT%TZ)"
flock -u 9
echo LOCK_RELEASED
