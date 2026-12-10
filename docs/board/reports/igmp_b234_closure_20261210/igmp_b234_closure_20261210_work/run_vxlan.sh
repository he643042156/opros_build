#!/bin/bash
# IGMP B2/B4 kernel-hop closure via OpenWrt VXLAN software bridge port.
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
echo "LOCK_HELD $(date -u +%FT%TZ) RUN=vxlan HOLD=$HOLD"
SERIAL_ATTACHED=0
TRACE_PRE=unknown
CLEANED=0
R(){ local cmd="$*" rc out attempt; for attempt in 1 2 3; do echo "### $(date -u +%FT%TZ) CMD: $cmd"; out=$(timeout 60 "$RS" "$cmd" 2>&1); rc=$?; printf '%s\n' "$out"; echo "### rc=$rc"; if [ "$rc" -ne 5 ]; then break; fi; sleep 2; done; }
D(){ echo "### $(date -u +%FT%TZ) DBGSH: $*"; python3 "$DB" --timeout "${DBGSH_TIMEOUT:-20}" "$*" 2>&1; echo "### dbgsh-rc=$?"; }
RCAP(){ local f=$1; shift; local cmd="$*"; echo "### $(date -u +%FT%TZ) RCAP: $cmd -> $f"; timeout 60 "$RS" "$cmd" > "$f" 2>&1; echo "### rc=$?"; }
CNT(){ local tag=$1; D "echo COUNTS_$tag; echo BFR=\$(grep -c 'bfr:' /sys/kernel/tracing/trace); echo BFI=\$(grep -c 'bfin:' /sys/kernel/tracing/trace); echo BUP=\$(grep -c 'bupd:' /sys/kernel/tracing/trace); echo N=\$(grep -c 'igmpn:' /sys/kernel/tracing/trace); echo A=\$(grep -c 'igmpa:' /sys/kernel/tracing/trace); echo R=\$(grep -c 'igmpar:' /sys/kernel/tracing/trace); echo M=\$(grep -c 'mrcv:' /sys/kernel/tracing/trace); echo TAIL_$tag; grep -E 'bfr:|bfin:|bupd:|igmpn:|igmpa:|igmpar:|mrcv:' /sys/kernel/tracing/trace | tail -20"; }
cleanup(){
  [ "$CLEANED" = "1" ] && return
  CLEANED=1
  echo "===== CLEANUP $(date -u +%FT%TZ) ====="
  D 'echo 0 > /sys/kernel/tracing/tracing_on 2>/dev/null; echo > /sys/kernel/tracing/kprobe_events 2>/dev/null; echo KPROBE_CLEARED'
  if [ "$TRACE_PRE" = "0" ]; then D 'umount /sys/kernel/tracing 2>/dev/null; echo UMOUNT_RC=$?; echo -n TRACEFS_MOUNTS_AFTER=; grep -c "/sys/kernel/tracing" /proc/mounts 2>/dev/null || echo 0'; fi
  R '/interface bridge port remove [find bridge=br-igmp-vx]'
  R '/interface vxlan vteps remove [find interface=vx1]'
  R '/interface vxlan remove [find name=vx1]'
  R '/interface bridge remove [find name=br-igmp-vx]'
  R '/ip address remove [find interface=br-igmp-vx]'
  if [ "$SERIAL_ATTACHED" = "1" ]; then lxc config device remove xgser owrt-serial >/dev/null 2>&1; SERIAL_ATTACHED=0; fi
  echo "CFG_HASH_AFTER=$(lxc config show xgser 2>/dev/null | sha256sum | awk '{print $1}')"
}
abort(){ echo "RESULT ABORT: $*"; cleanup; exit "${2:-1}"; }
trap 'cleanup' EXIT
echo "===== PREFLIGHT $(date -u +%FT%TZ) ====="
ping -c 3 -W 2 -q "$BOARD" | tail -2
D 'uname -r; echo -n MODULES=; grep -c . /proc/modules'
R '/interface bridge print'
R '/interface vxlan print'
R '/ip address print'
echo "===== SERIAL ATTACH $(date -u +%FT%TZ) ====="
if lxc config device list xgser 2>/dev/null | grep -q 'owrt-serial'; then abort "owrt-serial device already attached" 3; fi
lxc config device add xgser owrt-serial unix-char source=/dev/ttyUSB2 path=/dev/ttyUSB2 || abort "lxc device add failed" 3
SERIAL_ATTACHED=1
echo "CFG_HASH_PRE=$(lxc config show xgser | sha256sum | awk '{print $1}')"
lxc file push "$SER/owrt_check.sh" xgser/tmp/owrt_check.sh >/dev/null
lxc file push "$SER/owrt_vxlan_cycle.sh" xgser/tmp/owrt_vxlan_cycle.sh >/dev/null
lxc exec xgser -- sh /tmp/owrt_check.sh >/dev/null 2>&1; CHECK_RC=$?
echo "OWRT_CHECK_RC=$CHECK_RC"; [ "$CHECK_RC" = "0" ] || abort "OpenWrt console not ready" 4
echo "===== BRIDGE+VXLAN CREATE $(date -u +%FT%TZ) ====="
R '/interface bridge add name=br-igmp-vx igmp-snooping=yes protocol-mode=none'
R '/interface vxlan add name=vx1 vni=100 port=4789'
R '/interface vxlan vteps add interface=vx1 remote-ip=192.168.99.2'
R '/interface bridge port add bridge=br-igmp-vx interface=ether3 hw=no'
R '/interface bridge port add bridge=br-igmp-vx interface=vx1 hw=no'
R '/ip address add address=192.168.99.1/24 interface=br-igmp-vx'
sleep 2
R '/interface bridge print detail'
R '/interface bridge port print detail'
R '/interface vxlan print detail'
R '/interface vxlan vteps print detail'
R '/ip address print detail'
D 'ps w | grep -E "nova/bin/(bridge2|net)" | grep -v grep; echo NETDEVS; ls -d /sys/class/net/*vx* 2>/dev/null; ls -d /sys/class/net/br* 2>/dev/null'
echo "===== TRACE SETUP $(date -u +%FT%TZ) ====="
TRACE_PRE=$(python3 "$DB" --timeout 15 'grep -c "/sys/kernel/tracing" /proc/mounts' 2>/dev/null | tr -d '\r' | tail -1)
echo "TRACE_PRE_MOUNTED=$TRACE_PRE"
D 'PRE=$(grep -c "/sys/kernel/tracing" /proc/mounts); if [ "$PRE" -eq 0 ]; then mount -t tracefs nodev /sys/kernel/tracing 2>/dev/null; fi; echo 0 > /sys/kernel/tracing/tracing_on; echo > /sys/kernel/tracing/kprobe_events; for p in "p:bfr br_handle_frame" "p:bfin br_handle_frame_finish" "p:bupd br_fdb_update" "p:mrcv br_multicast_rcv" "p:igmpn br_igmp_notify" "p:igmpa br_igmp_add"; do echo "$p" >> /sys/kernel/tracing/kprobe_events 2>/dev/null; done; echo "r:igmpar br_igmp_add ret=\$retval" >> /sys/kernel/tracing/kprobe_events 2>/dev/null; echo 1 > /sys/kernel/tracing/tracing_on; echo > /sys/kernel/tracing/trace; echo TRACE_READY; cat /sys/kernel/tracing/kprobe_events'
CNT BASE
R '/interface bridge mdb print detail'
lxc exec xgser -- sh /tmp/owrt_vxlan_cycle.sh "$HOLD" > "$SER/vxlan_cycle.log" 2>&1 &
SPID=$!
sleep 10
CNT VXA
R '/interface bridge mdb print detail; :put "=== bridge ==="; /interface bridge print detail; :put "=== host ==="; /interface bridge host print detail'
D 'B2=$(pidof bridge2); echo B2PID=$B2; if [ -n "$B2" ]; then ls -l /proc/$B2/fd 2>/dev/null | head -20; fi'
sleep 6
CNT VXB
wait $SPID; SRC=$?
echo "SERIAL_RC_VX=$SRC"
cat "$SER/vxlan_cycle.log"
sleep 2
CNT VXP1
R '/interface bridge mdb print detail'
sleep 6
CNT VXP2
R '/interface bridge mdb print detail'
echo "===== CLEANUP PHASE $(date -u +%FT%TZ) ====="
cleanup
D 'echo POST_CLEANUP; ps w | grep -E "nova/bin/(bridge2|net)" | grep -v grep; echo NETDEVS; ls -d /sys/class/net/*vx* 2>/dev/null; ls -d /sys/class/net/br* 2>/dev/null; echo NONE'
R '/interface bridge print'
R '/interface vxlan print'
R '/interface vxlan vteps print'
R '/ip address print'
RCAP "$W/final/export_vxlan_after.rsc" '/export'
if diff -u <(grep -v '^# 2026-11-18' "$W/final/export_before_plain.rsc") <(grep -v '^# 2026-11-18' "$W/final/export_vxlan_after.rsc") > "$W/final/export_diff_vxlan.txt" 2>&1; then echo "EXPORT_BODY_DIFF_RC=0"; else echo "EXPORT_BODY_DIFF_RC=nonzero"; cat "$W/final/export_diff_vxlan.txt"; fi
R '/system resource print'
ping -c 3 -W 2 -q "$BOARD" | tail -2
D 'echo FINAL_GUEST; uname -r; grep -c . /proc/modules'
echo "RESULT VXLAN_DONE $(date -u +%FT%TZ)"
flock -u 9
echo LOCK_RELEASED
