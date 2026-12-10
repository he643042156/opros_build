#!/bin/bash
# IGMP B2-B4 board closure run (RAM-only, runtime-only).
# MODE=plain|vlan  CYCLES=N  HOLD=seconds
set -u
W=/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/realdevice_merge/staging/wp12/pon_campaign/igmp_b234_closure_20261210_work
RS=/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/realdevice_merge/staging/wp12/pon_campaign/final_acceptance_20261210_work/roscli.sh
DB=/home/free/xg-040g-md/bin/xg_dbgsh.py
SER=$W/serial
mkdir -p "$W/logs" "$W/final" "$SER"
MODE=${MODE:-plain}
CYCLES=${CYCLES:-1}
HOLD=${HOLD:-20}
BOARD=192.168.50.136
CFG_BASELINE=2dc7897d0a2ce0b66d69ddaf365fffe97419993630d08bb11f19662e61ab91f4

cd /home/free/xg-040g-md/fwdfast_rea
exec 9>>work/cli_test_726/.lock
if ! flock -n 9; then echo "RESULT LOCK_BUSY"; exit 8; fi
echo "LOCK_HELD $(date -u +%FT%TZ) MODE=$MODE CYCLES=$CYCLES HOLD=$HOLD"

SERIAL_ATTACHED=0
TRACE_PRE=unknown
BRIDGE_CREATED=0
CLEANED=0

R(){ local cmd="$*" rc out attempt; for attempt in 1 2 3; do echo "### $(date -u +%FT%TZ) CMD: $cmd"; out=$(timeout 60 "$RS" "$cmd" 2>&1); rc=$?; printf '%s\n' "$out"; echo "### rc=$rc"; if [ "$rc" -ne 5 ]; then break; fi; sleep 2; done; }
D(){ echo "### $(date -u +%FT%TZ) DBGSH: $*"; python3 "$DB" --timeout "${DBGSH_TIMEOUT:-20}" "$*" 2>&1; echo "### dbgsh-rc=$?"; }
RCAP(){ local f=$1; shift; local cmd="$*"; echo "### $(date -u +%FT%TZ) RCAP: $cmd -> $f"; timeout 60 "$RS" "$cmd" > "$f" 2>&1; local rc=$?; echo "### rc=$rc"; }
CNT(){ local tag=$1; D "echo COUNTS_$tag; echo N=\$(grep -c 'igmpn:' /sys/kernel/tracing/trace); echo A=\$(grep -c 'igmpa:' /sys/kernel/tracing/trace); echo R=\$(grep -c 'igmpar:' /sys/kernel/tracing/trace); echo M=\$(grep -c 'mrcv:' /sys/kernel/tracing/trace); echo TAIL_$tag; grep -E 'igmpn:|igmpa:|igmpar:|mrcv:' /sys/kernel/tracing/trace | tail -15"; }

cleanup(){
  [ "$CLEANED" = "1" ] && return
  CLEANED=1
  echo "===== CLEANUP $(date -u +%FT%TZ) ====="
  D 'echo 0 > /sys/kernel/tracing/tracing_on 2>/dev/null; echo > /sys/kernel/tracing/kprobe_events 2>/dev/null; echo KPROBE_CLEARED; echo -n KPROBE_LINES=; grep -c . /sys/kernel/tracing/kprobe_events 2>/dev/null || echo 0'
  if [ "$TRACE_PRE" = "0" ]; then
    D 'umount /sys/kernel/tracing 2>/dev/null; echo UMOUNT_RC=$?; echo -n TRACEFS_MOUNTS_AFTER=; grep -c "/sys/kernel/tracing" /proc/mounts 2>/dev/null || echo 0'
  fi
  if [ "$BRIDGE_CREATED" = "1" ]; then
    R '/interface bridge port remove [find bridge=br-igmp]'
    R '/interface bridge remove [find name=br-igmp]'
    BRIDGE_CREATED=0
  fi
  if [ "$SERIAL_ATTACHED" = "1" ]; then
    lxc config device remove xgser owrt-serial >/dev/null 2>&1
    SERIAL_ATTACHED=0
  fi
  echo "CFG_HASH_AFTER=$(lxc config show xgser 2>/dev/null | sha256sum | awk '{print $1}')"
}
abort(){ echo "RESULT ABORT: $*"; cleanup; exit "${2:-1}"; }
trap 'cleanup' EXIT

echo "===== PREFLIGHT $(date -u +%FT%TZ) ====="
ping -c 3 -W 2 -q "$BOARD" | tail -2
D 'uname -r; echo -n MODULES=; grep -c . /proc/modules; sha256sum /ros/lib/modules/6.18.60/net/bridge/bridge2.ko /ros/nova/bin/bridge2; echo KALLSYMS; grep -E " br_igmp_notify| br_igmp_add| br_igmp_rtnl_init" /proc/kallsyms'
BR=$(timeout 60 "$RS" '/interface bridge print detail' 2>&1); BRRC=$?
echo "$BR"; echo "BRIDGE_PRE_RC=$BRRC"
if printf '%s' "$BR" | grep -q 'name="'; then abort "existing bridge present before test" 2; fi
RCAP "$W/final/export_before_$MODE.rsc" '/export'
R '/system resource print'

echo "===== SERIAL ATTACH + CHECK $(date -u +%FT%TZ) ====="
if lxc config device list xgser 2>/dev/null | grep -q 'owrt-serial'; then abort "owrt-serial device already attached by someone else" 3; fi
lxc config device add xgser owrt-serial unix-char source=/dev/ttyUSB2 path=/dev/ttyUSB2 || abort "lxc device add failed" 3
SERIAL_ATTACHED=1
CFG_PRE=$(lxc config show xgser | sha256sum | awk '{print $1}')
echo "CFG_HASH_PRE=$CFG_PRE"
[ "$CFG_PRE" = "$CFG_BASELINE" ] || echo "WARN CFG_HASH_PRE_DIFFERS_FROM_PREP_BASELINE"
lxc file push "$SER/owrt_check.sh" xgser/tmp/owrt_check.sh >/dev/null
lxc file push "$SER/owrt_cycle.sh" xgser/tmp/owrt_cycle.sh >/dev/null
lxc file push "$SER/owrt_final.sh" xgser/tmp/owrt_final.sh >/dev/null
lxc exec xgser -- sh /tmp/owrt_check.sh; CHECK_RC=$?
echo "OWRT_CHECK_RC=$CHECK_RC"
[ "$CHECK_RC" = "0" ] || abort "OpenWrt console not ready" 4

echo "===== BRIDGE CREATE $(date -u +%FT%TZ) ====="
if [ "$MODE" = "vlan" ]; then
  R '/interface bridge add name=br-igmp igmp-snooping=yes protocol-mode=none vlan-filtering=yes'
  R '/interface bridge port add bridge=br-igmp interface=ether3'
  R '/interface bridge vlan add bridge=br-igmp vlan-ids=10 tagged=ether3'
else
  R '/interface bridge add name=br-igmp igmp-snooping=yes protocol-mode=none'
  R '/interface bridge port add bridge=br-igmp interface=ether3'
fi
sleep 2
BRIDGE_CREATED=1
R '/interface bridge print detail'
R '/interface bridge port print detail'
if [ "$MODE" = "vlan" ]; then R '/interface bridge vlan print detail'; fi
R '/interface bridge mdb print detail'
R '/interface bridge host print detail'
D 'ps w | grep -E "nova/bin/(bridge2|net)" | grep -v grep; echo NETDEVS; ls -d /sys/class/net/br* 2>/dev/null; echo BRIDGEDIRS; ls -d /sys/class/net/*/bridge 2>/dev/null'

echo "===== TRACE SETUP $(date -u +%FT%TZ) ====="
TRACE_PRE=$(python3 "$DB" --timeout 15 'grep -c "/sys/kernel/tracing" /proc/mounts' 2>/dev/null | tr -d '\r' | tail -1)
echo "TRACE_PRE_MOUNTED=$TRACE_PRE"
D 'PRE=$(grep -c "/sys/kernel/tracing" /proc/mounts); if [ "$PRE" -eq 0 ]; then mount -t tracefs nodev /sys/kernel/tracing 2>/dev/null; echo MOUNT_RC=$?; fi; echo 0 > /sys/kernel/tracing/tracing_on; echo > /sys/kernel/tracing/kprobe_events; echo "p:igmpn br_igmp_notify port=%x0 skb=%x1 vid=%x2" >> /sys/kernel/tracing/kprobe_events 2>/dev/null || echo "p:igmpn br_igmp_notify" >> /sys/kernel/tracing/kprobe_events; echo "p:igmpa br_igmp_add" >> /sys/kernel/tracing/kprobe_events; echo "r:igmpar br_igmp_add ret=\$retval" >> /sys/kernel/tracing/kprobe_events; echo "p:mrcv br_multicast_rcv" >> /sys/kernel/tracing/kprobe_events; echo 1 > /sys/kernel/tracing/tracing_on; echo > /sys/kernel/tracing/trace; echo TRACE_READY; cat /sys/kernel/tracing/kprobe_events'

CNT BASE
R '/interface bridge mdb print detail'

for c in $(seq 1 "$CYCLES"); do
  echo "===== CYCLE $c $(date -u +%FT%TZ) ====="
  lxc exec xgser -- sh /tmp/owrt_cycle.sh "$HOLD" "$MODE" > "$SER/cycle${c}_${MODE}.log" 2>&1 &
  SPID=$!
  sleep 4
  CNT "C${c}_MID1"
  R '/interface bridge mdb print detail; :put "=== bridge ==="; /interface bridge print detail; :put "=== host ==="; /interface bridge host print detail'
  D 'B2=$(pidof bridge2); echo B2PID=$B2; if [ -n "$B2" ]; then echo CMDLINE=$(tr "\0" " " < /proc/$B2/cmdline); ls -l /proc/$B2/fd 2>/dev/null | head -25; for f in 1 2; do T=$(readlink /proc/$B2/fd/$f); echo FD$f=$T; case "$T" in /*) tail -30 "$T" 2>/dev/null;; esac; done; fi'
  sleep 6
  CNT "C${c}_MID2"
  wait $SPID; SRC=$?
  echo "SERIAL_RC_C${c}=$SRC"
  cat "$SER/cycle${c}_${MODE}.log"
  sleep 2
  CNT "C${c}_POST1"
  R '/interface bridge mdb print detail'
  sleep 6
  CNT "C${c}_POST2"
  R '/interface bridge mdb print detail'
  sleep 2
done

echo "===== OPENWRT FINAL CHECK $(date -u +%FT%TZ) ====="
lxc exec xgser -- sh /tmp/owrt_final.sh; FINAL_RC=$?
echo "OWRT_FINAL_RC=$FINAL_RC"

echo "===== CLEANUP PHASE $(date -u +%FT%TZ) ====="
cleanup
D 'echo POST_CLEANUP; ps w | grep -E "nova/bin/(bridge2|net)" | grep -v grep; ls -d /sys/class/net/br* 2>/dev/null; echo NONE'
R '/interface bridge print'
R '/interface bridge port print'
R '/interface bridge mdb print'
RCAP "$W/final/export_after_$MODE.rsc" '/export'
if diff -u "$W/final/export_before_$MODE.rsc" "$W/final/export_after_$MODE.rsc" > "$W/final/export_diff_$MODE.txt" 2>&1; then
  echo "EXPORT_DIFF_RC=0"
else
  echo "EXPORT_DIFF_RC=nonzero"
  cat "$W/final/export_diff_$MODE.txt"
fi
R '/system resource print'
ping -c 3 -W 2 -q "$BOARD" | tail -2
D 'echo FINAL_GUEST; uname -r; grep -c . /proc/modules'
echo "RESULT RUN_DONE $(date -u +%FT%TZ) MODE=$MODE"
flock -u 9
echo LOCK_RELEASED
