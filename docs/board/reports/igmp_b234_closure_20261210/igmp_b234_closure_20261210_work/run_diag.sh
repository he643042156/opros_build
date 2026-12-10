#!/bin/bash
# IGMP B2 diagnostic run: early-path probes + per-port counters + hw=no variant.
set -u
W=/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/realdevice_merge/staging/wp12/pon_campaign/igmp_b234_closure_20261210_work
RS=/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/realdevice_merge/staging/wp12/pon_campaign/final_acceptance_20261210_work/roscli.sh
DB=/home/free/xg-040g-md/bin/xg_dbgsh.py
SER=$W/serial
HOLD=${HOLD:-20}
BOARD=192.168.50.136
CFG_BASELINE=2dc7897d0a2ce0b66d69ddaf365fffe97419993630d08bb11f19662e61ab91f4

cd /home/free/xg-040g-md/fwdfast_rea
exec 9>>work/cli_test_726/.lock
if ! flock -n 9; then echo "RESULT LOCK_BUSY"; exit 8; fi
echo "LOCK_HELD $(date -u +%FT%TZ) RUN=diag HOLD=$HOLD"

SERIAL_ATTACHED=0
TRACE_PRE=unknown
BRIDGE_CREATED=0
CLEANED=0

R(){ local cmd="$*" rc out attempt; for attempt in 1 2 3; do echo "### $(date -u +%FT%TZ) CMD: $cmd"; out=$(timeout 60 "$RS" "$cmd" 2>&1); rc=$?; printf '%s\n' "$out"; echo "### rc=$rc"; if [ "$rc" -ne 5 ]; then break; fi; sleep 2; done; }
D(){ echo "### $(date -u +%FT%TZ) DBGSH: $*"; python3 "$DB" --timeout "${DBGSH_TIMEOUT:-20}" "$*" 2>&1; echo "### dbgsh-rc=$?"; }
RCAP(){ local f=$1; shift; local cmd="$*"; echo "### $(date -u +%FT%TZ) RCAP: $cmd -> $f"; timeout 60 "$RS" "$cmd" > "$f" 2>&1; local rc=$?; echo "### rc=$rc"; }
CNT(){ local tag=$1; D "echo COUNTS_$tag; echo BFR=\$(grep -c 'bfr:' /sys/kernel/tracing/trace); echo BFI=\$(grep -c 'bfin:' /sys/kernel/tracing/trace); echo BUP=\$(grep -c 'bupd:' /sys/kernel/tracing/trace); echo N=\$(grep -c 'igmpn:' /sys/kernel/tracing/trace); echo A=\$(grep -c 'igmpa:' /sys/kernel/tracing/trace); echo R=\$(grep -c 'igmpar:' /sys/kernel/tracing/trace); echo M=\$(grep -c 'mrcv:' /sys/kernel/tracing/trace); echo TAIL_$tag; grep -E 'bfr:|bfin:|bupd:|igmpn:|igmpa:|igmpar:|mrcv:' /sys/kernel/tracing/trace | tail -20"; }
SNAP(){ local tag=$1; D "echo SNAP_$tag; echo NETDEV; grep -E 'eth[0-5]:' /proc/net/dev; echo ETH1STATS; echo -n rx_packets=; cat /sys/class/net/eth1/statistics/rx_packets; echo -n rx_bytes=; cat /sys/class/net/eth1/statistics/rx_bytes; echo -n rx_dropped=; cat /sys/class/net/eth1/statistics/rx_dropped; echo -n rx_missed_errors=; cat /sys/class/net/eth1/statistics/rx_missed_errors; echo -n rx_multicast=; cat /sys/class/net/eth1/statistics/multicast; echo BR0STATS; echo -n rx_packets=; cat /sys/class/net/br0/statistics/rx_packets 2>/dev/null; echo -n rx_dropped=; cat /sys/class/net/br0/statistics/rx_dropped 2>/dev/null; echo -n rx_multicast=; cat /sys/class/net/br0/statistics/multicast 2>/dev/null; echo FLAGS; echo -n eth1_flags=; cat /sys/class/net/eth1/flags 2>/dev/null; echo -n br0_flags=; cat /sys/class/net/br0/flags 2>/dev/null; echo -n brport_state=; cat /sys/class/net/eth1/brport/state 2>/dev/null; echo DEVMCAST; grep eth1 /proc/net/dev_mcast 2>/dev/null; echo FP; cat /sys/kernel/fp_bridge_active /sys/kernel/fp_bridge_counter 2>/dev/null; echo ETHTOOL; ethtool -S eth1 2>/dev/null | grep -i -E 'multicast|rx_' | head -25"; }

cleanup(){
  [ "$CLEANED" = "1" ] && return
  CLEANED=1
  echo "===== CLEANUP $(date -u +%FT%TZ) ====="
  D 'echo 0 > /sys/kernel/tracing/tracing_on 2>/dev/null; echo > /sys/kernel/tracing/kprobe_events 2>/dev/null; echo KPROBE_CLEARED'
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
D 'uname -r; echo -n MODULES=; grep -c . /proc/modules; sha256sum /ros/lib/modules/6.18.60/net/bridge/bridge2.ko /ros/nova/bin/bridge2; echo KALLSYMS; grep -E " br_igmp_notify| br_igmp_add| br_igmp_rtnl_init| br_handle_frame$| br_handle_frame_finish| br_fdb_update" /proc/kallsyms | head'
BR=$(timeout 60 "$RS" '/interface bridge print detail' 2>&1); BRRC=$?
echo "$BR"; echo "BRIDGE_PRE_RC=$BRRC"
if printf '%s' "$BR" | grep -q 'name="'; then abort "existing bridge present before test" 2; fi

echo "===== SERIAL ATTACH + CHECK $(date -u +%FT%TZ) ====="
if lxc config device list xgser 2>/dev/null | grep -q 'owrt-serial'; then abort "owrt-serial device already attached" 3; fi
lxc config device add xgser owrt-serial unix-char source=/dev/ttyUSB2 path=/dev/ttyUSB2 || abort "lxc device add failed" 3
SERIAL_ATTACHED=1
CFG_PRE=$(lxc config show xgser | sha256sum | awk '{print $1}')
echo "CFG_HASH_PRE=$CFG_PRE"
[ "$CFG_PRE" = "$CFG_BASELINE" ] || echo "WARN CFG_HASH_PRE_DIFFERS_FROM_PREP_BASELINE"
lxc file push "$SER/owrt_check.sh" xgser/tmp/owrt_check.sh >/dev/null
lxc file push "$SER/owrt_cycle_diag.sh" xgser/tmp/owrt_cycle_diag.sh >/dev/null
lxc exec xgser -- sh /tmp/owrt_check.sh >/dev/null 2>&1; CHECK_RC=$?
echo "OWRT_CHECK_RC=$CHECK_RC"
[ "$CHECK_RC" = "0" ] || abort "OpenWrt console not ready" 4

echo "===== BRIDGE CREATE $(date -u +%FT%TZ) ====="
R '/interface bridge add name=br-igmp igmp-snooping=yes protocol-mode=none'
R '/interface bridge port add bridge=br-igmp interface=ether3'
sleep 2
BRIDGE_CREATED=1
R '/interface bridge print detail'
R '/interface bridge port print detail'
R '/interface bridge host print detail'
D 'ps w | grep -E "nova/bin/(bridge2|net)" | grep -v grep; echo NETDEVS; ls -d /sys/class/net/br* 2>/dev/null'

echo "===== TRACE SETUP $(date -u +%FT%TZ) ====="
TRACE_PRE=$(python3 "$DB" --timeout 15 'grep -c "/sys/kernel/tracing" /proc/mounts' 2>/dev/null | tr -d '\r' | tail -1)
echo "TRACE_PRE_MOUNTED=$TRACE_PRE"
D 'PRE=$(grep -c "/sys/kernel/tracing" /proc/mounts); if [ "$PRE" -eq 0 ]; then mount -t tracefs nodev /sys/kernel/tracing 2>/dev/null; fi; echo 0 > /sys/kernel/tracing/tracing_on; echo > /sys/kernel/tracing/kprobe_events; for p in "p:bfr br_handle_frame" "p:bfin br_handle_frame_finish" "p:bupd br_fdb_update" "p:mrcv br_multicast_rcv" "p:igmpn br_igmp_notify" "p:igmpa br_igmp_add"; do echo "$p" >> /sys/kernel/tracing/kprobe_events 2>/dev/null; done; echo "r:igmpar br_igmp_add ret=\$retval" >> /sys/kernel/tracing/kprobe_events 2>/dev/null; echo 1 > /sys/kernel/tracing/tracing_on; echo > /sys/kernel/tracing/trace; echo TRACE_READY; cat /sys/kernel/tracing/kprobe_events'

SNAP BASE
CNT BASE

for c in 1 2; do
  echo "===== DIAG CYCLE $c $(date -u +%FT%TZ) ====="
  if [ "$c" = "2" ]; then
    R '/interface bridge port set [find bridge=br-igmp interface=ether3] hw=no'
    R '/interface bridge port print detail'
    D 'echo 0 > /sys/kernel/tracing/tracing_on; echo > /sys/kernel/tracing/trace; echo 1 > /sys/kernel/tracing/tracing_on; echo TRACE_RESET'
  fi
  lxc exec xgser -- sh /tmp/owrt_cycle_diag.sh "$HOLD" > "$SER/diag_cycle${c}.log" 2>&1 &
  SPID=$!
  sleep 8
  CNT "D${c}A"
  SNAP "D${c}A"
  R '/interface bridge mdb print detail; :put "=== host ==="; /interface bridge host print detail'
  sleep 5
  CNT "D${c}B"
  SNAP "D${c}B"
  wait $SPID; SRC=$?
  echo "SERIAL_RC_D${c}=$SRC"
  cat "$SER/diag_cycle${c}.log"
  sleep 2
  CNT "D${c}P1"
  SNAP "D${c}P1"
  R '/interface bridge mdb print detail'
  sleep 5
  CNT "D${c}P2"
  SNAP "D${c}P2"
done

echo "===== CLEANUP PHASE $(date -u +%FT%TZ) ====="
cleanup
D 'echo POST_CLEANUP; ps w | grep -E "nova/bin/(bridge2|net)" | grep -v grep; ls -d /sys/class/net/br* 2>/dev/null; echo NONE'
R '/interface bridge print'
RCAP "$W/final/export_diag_after.rsc" '/export'
R '/system resource print'
ping -c 3 -W 2 -q "$BOARD" | tail -2
D 'echo FINAL_GUEST; uname -r; grep -c . /proc/modules'
echo "RESULT DIAG_DONE $(date -u +%FT%TZ)"
flock -u 9
echo LOCK_RELEASED
