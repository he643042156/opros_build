#!/bin/bash
# IGMP B2-B4 physical-port closure rerun with ENABLED kprobe events + in-run sanity.
set -u
W=/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/realdevice_merge/staging/wp12/pon_campaign/igmp_b234_closure_20261210_work
RS=/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/realdevice_merge/staging/wp12/pon_campaign/final_acceptance_20261210_work/roscli.sh
DB=/home/free/xg-040g-md/bin/xg_dbgsh.py
SER=$W/serial
HOLD=${HOLD:-20}
BOARD=192.168.50.136
cd /home/free/xg-040g-md/fwdfast_rea
exec 9>>work/cli_test_726/.lock
if ! flock -n 9; then echo "RESULT LOCK_BUSY"; exit 8; fi
echo "LOCK_HELD $(date -u +%FT%TZ) RUN=plain2 HOLD=$HOLD"
SERIAL_ATTACHED=0
TRACE_PRE=unknown
BRIDGE_CREATED=0
CLEANED=0
R(){ local cmd="$*" rc out attempt; for attempt in 1 2 3 4 5; do echo "### $(date -u +%FT%TZ) CMD: $cmd"; out=$(timeout 40 "$RS" "$cmd" 2>&1); rc=$?; printf '%s\n' "$out"; echo "### rc=$rc"; if [ "$rc" -ne 5 ]; then sleep 1; return 0; fi; echo "### auth-retry $attempt"; sleep 3; done; echo "### R_FAILED_AUTH: $cmd"; return 5; }
D(){ echo "### $(date -u +%FT%TZ) DBGSH: $*"; python3 "$DB" --timeout "${DBGSH_TIMEOUT:-20}" "$*" 2>&1; echo "### dbgsh-rc=$?"; }
RCAP(){ local f=$1; shift; local cmd="$*"; echo "### $(date -u +%FT%TZ) RCAP: $cmd -> $f"; timeout 40 "$RS" "$cmd" > "$f" 2>&1; echo "### rc=$?"; sleep 1; }
CNT(){ local tag=$1; D "echo COUNTS_$tag; echo BFR=\$(grep -c 'bfr:' /sys/kernel/tracing/trace); echo BFI=\$(grep -c 'bfin:' /sys/kernel/tracing/trace); echo BUP=\$(grep -c 'bupd:' /sys/kernel/tracing/trace); echo N=\$(grep -c 'igmpn:' /sys/kernel/tracing/trace); echo A=\$(grep -c 'igmpa:' /sys/kernel/tracing/trace); echo R=\$(grep -c 'igmpar:' /sys/kernel/tracing/trace); echo M=\$(grep -c 'mrcv:' /sys/kernel/tracing/trace); echo TAIL_$tag; grep -E 'bfr:|bfin:|bupd:|igmpn:|igmpa:|igmpar:|mrcv:' /sys/kernel/tracing/trace | tail -20"; }
cleanup(){
  [ "$CLEANED" = "1" ] && return
  CLEANED=1
  echo "===== CLEANUP $(date -u +%FT%TZ) ====="
  D 'echo 0 > /sys/kernel/tracing/tracing_on 2>/dev/null; echo 0 > /sys/kernel/tracing/events/kprobes/enable 2>/dev/null; echo > /sys/kernel/tracing/kprobe_events 2>/dev/null; echo KPROBE_CLEARED'
  if [ "$TRACE_PRE" = "0" ]; then D 'umount /sys/kernel/tracing 2>/dev/null; echo UMOUNT_RC=$?; echo -n TRACEFS_MOUNTS_AFTER=; grep -c "/sys/kernel/tracing" /proc/mounts 2>/dev/null || echo 0'; fi
  R '/interface bridge port remove [find bridge=br-igmp]'
  R '/interface bridge remove [find name=br-igmp]'
  if [ "$SERIAL_ATTACHED" = "1" ]; then lxc config device remove xgser owrt-serial >/dev/null 2>&1; SERIAL_ATTACHED=0; fi
  echo "CFG_HASH_AFTER=$(lxc config show xgser 2>/dev/null | sha256sum | awk '{print $1}')"
}
abort(){ echo "RESULT ABORT: $*"; cleanup; exit "${2:-1}"; }
trap 'cleanup' EXIT
echo "===== PREFLIGHT $(date -u +%FT%TZ) ====="
ping -c 3 -W 2 -q "$BOARD" | tail -2
D 'uname -r; echo -n MODULES=; grep -c . /proc/modules; sha256sum /ros/lib/modules/6.18.60/net/bridge/bridge2.ko /ros/nova/bin/bridge2; grep -E " br_igmp_notify| br_igmp_add" /proc/kallsyms'
R '/interface bridge print'
R '/ip address print'
echo "===== SERIAL ATTACH + CHECK $(date -u +%FT%TZ) ====="
if lxc config device list xgser 2>/dev/null | grep -q 'owrt-serial'; then abort "owrt-serial device already attached" 3; fi
lxc config device add xgser owrt-serial unix-char source=/dev/ttyUSB2 path=/dev/ttyUSB2 || abort "lxc device add failed" 3
SERIAL_ATTACHED=1
echo "CFG_HASH_PRE=$(lxc config show xgser | sha256sum | awk '{print $1}')"
lxc file push "$SER/owrt_check.sh" xgser/tmp/owrt_check.sh >/dev/null
lxc file push "$SER/owrt_cycle.sh" xgser/tmp/owrt_cycle.sh >/dev/null
lxc exec xgser -- sh /tmp/owrt_check.sh >/dev/null 2>&1; CHECK_RC=$?
echo "OWRT_CHECK_RC=$CHECK_RC"; [ "$CHECK_RC" = "0" ] || abort "OpenWrt console not ready" 4
echo "===== BRIDGE CREATE $(date -u +%FT%TZ) ====="
R '/interface bridge add name=br-igmp igmp-snooping=yes protocol-mode=none'
R '/interface bridge port add bridge=br-igmp interface=ether3'
sleep 2
BRIDGE_CREATED=1
R '/interface bridge print detail'
R '/interface bridge port print detail'
R '/interface bridge host print detail'
D 'ps w | grep -E "nova/bin/(bridge2|net)" | grep -v grep'
echo "===== TRACE SETUP + SANITY $(date -u +%FT%TZ) ====="
TRACE_PRE=$(python3 "$DB" --timeout 15 'grep -c "/sys/kernel/tracing" /proc/mounts' 2>/dev/null | tr -d '\r' | tail -1)
echo "TRACE_PRE_MOUNTED=$TRACE_PRE"
D 'mount -t tracefs nodev /sys/kernel/tracing 2>/dev/null; echo 0 > /sys/kernel/tracing/tracing_on; echo 0 > /sys/kernel/tracing/events/kprobes/enable 2>/dev/null; echo > /sys/kernel/tracing/kprobe_events 2>/dev/null; echo "p:ksan vfs_read" >> /sys/kernel/tracing/kprobe_events; echo ADD_Ksan=$?; echo 1 > /sys/kernel/tracing/events/kprobes/enable; echo -n EN_SANITY=; cat /sys/kernel/tracing/events/kprobes/enable; echo 1 > /sys/kernel/tracing/tracing_on; echo > /sys/kernel/tracing/trace; cat /proc/version >/dev/null; echo 0 > /sys/kernel/tracing/tracing_on; echo -n SANITY_HITS=; grep -c ksan: /sys/kernel/tracing/trace; echo 0 > /sys/kernel/tracing/events/kprobes/enable; echo > /sys/kernel/tracing/kprobe_events'
D 'echo 0 > /sys/kernel/tracing/tracing_on; echo > /sys/kernel/tracing/kprobe_events; for p in "p:bfr br_handle_frame" "p:bfin br_handle_frame_finish" "p:bupd br_fdb_update" "p:mrcv br_multicast_rcv" "p:igmpn br_igmp_notify" "p:igmpa br_igmp_add"; do echo "$p" >> /sys/kernel/tracing/kprobe_events 2>/dev/null; done; echo "r:igmpar br_igmp_add ret=\$retval" >> /sys/kernel/tracing/kprobe_events 2>/dev/null; echo 1 > /sys/kernel/tracing/events/kprobes/enable; echo -n EN_KPROBES=; cat /sys/kernel/tracing/events/kprobes/enable; echo 1 > /sys/kernel/tracing/tracing_on; echo > /sys/kernel/tracing/trace; echo TRACE_READY; cat /sys/kernel/tracing/kprobe_events'
CNT BASE
R '/interface bridge mdb print detail'
lxc exec xgser -- sh /tmp/owrt_cycle.sh "$HOLD" plain > "$SER/plain2_cycle.log" 2>&1 &
SPID=$!
sleep 10
CNT C1A
R '/interface bridge mdb print detail; :put "=== bridge ==="; /interface bridge print detail; :put "=== host ==="; /interface bridge host print detail'
D 'B2=$(pidof bridge2); echo B2PID=$B2; if [ -n "$B2" ]; then ls -l /proc/$B2/fd 2>/dev/null | head -20; fi'
sleep 6
CNT C1B
wait $SPID; SRC=$?
echo "SERIAL_RC=$SRC"
cat "$SER/plain2_cycle.log"
sleep 2
CNT C1P1
R '/interface bridge mdb print detail'
sleep 6
CNT C1P2
R '/interface bridge mdb print detail'
echo "===== CLEANUP PHASE $(date -u +%FT%TZ) ====="
cleanup
D 'echo POST_CLEANUP; ps w | grep -E "nova/bin/(bridge2|net)" | grep -v grep; ls -d /sys/class/net/br* 2>/dev/null; echo NONE'
R '/interface bridge print'
R '/interface bridge port print'
R '/interface bridge mdb print'
R '/ip address print'
RCAP "$W/final/export_plain2_after.rsc" '/export'
if diff -u <(grep -v '^# 2026-11-18' "$W/final/export_before_plain.rsc") <(grep -v '^# 2026-11-18' "$W/final/export_plain2_after.rsc") > "$W/final/export_diff_plain2.txt" 2>&1; then echo "EXPORT_BODY_DIFF_RC=0"; else echo "EXPORT_BODY_DIFF_RC=nonzero"; cat "$W/final/export_diff_plain2.txt"; fi
R '/system resource print'
ping -c 3 -W 2 -q "$BOARD" | tail -2
D 'echo FINAL_GUEST; uname -r; grep -c . /proc/modules'
echo "RESULT PLAIN2_DONE $(date -u +%FT%TZ)"
flock -u 9
echo LOCK_RELEASED
