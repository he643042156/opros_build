#!/bin/bash
# B4 diag: probe netlink_setsockopt at daemon startup + IGMP cycle; enabled events.
set -u
W=/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/realdevice_merge/staging/wp12/pon_campaign/igmp_b234_closure_20261210_work
RS=/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/realdevice_merge/staging/wp12/pon_campaign/final_acceptance_20261210_work/roscli.sh
DB=/home/free/xg-040g-md/bin/xg_dbgsh.py
SER=$W/serial
HOLD=${HOLD:-15}
BOARD=192.168.50.136
cd /home/free/xg-040g-md/fwdfast_rea
exec 9>>work/cli_test_726/.lock
if ! flock -n 9; then echo "RESULT LOCK_BUSY"; exit 8; fi
echo "LOCK_HELD $(date -u +%FT%TZ) RUN=b4diag HOLD=$HOLD"
SERIAL_ATTACHED=0
TRACE_PRE=unknown
BRIDGE_CREATED=0
CLEANED=0
R(){ local cmd="$*" rc out attempt; for attempt in 1 2 3 4 5; do echo "### $(date -u +%FT%TZ) CMD: $cmd"; out=$(timeout 40 "$RS" "$cmd" 2>&1); rc=$?; printf '%s\n' "$out"; echo "### rc=$rc"; if [ "$rc" -ne 5 ]; then sleep 1; return 0; fi; sleep 3; done; echo "### R_FAILED_AUTH: $cmd"; return 5; }
D(){ echo "### $(date -u +%FT%TZ) DBGSH: $*"; python3 "$DB" --timeout "${DBGSH_TIMEOUT:-20}" "$*" 2>&1; echo "### dbgsh-rc=$?"; }
CNT(){ local tag=$1; D "echo COUNTS_$tag; echo NLS=\$(grep -c 'nls:' /sys/kernel/tracing/trace); echo NLSR=\$(grep -c 'nlsr:' /sys/kernel/tracing/trace); echo BFR=\$(grep -c 'bfr:' /sys/kernel/tracing/trace); echo N=\$(grep -c 'igmpn:' /sys/kernel/tracing/trace); echo A=\$(grep -c 'igmpa:' /sys/kernel/tracing/trace); echo R=\$(grep -c 'igmpar:' /sys/kernel/tracing/trace); echo M=\$(grep -c 'mrcv:' /sys/kernel/tracing/trace); echo NLS_LINES; grep -E 'nls:|nlsr:' /sys/kernel/tracing/trace | tail -25; echo IGMP_LINES; grep -E 'igmpn:|igmpa:|igmpar:|mrcv:' /sys/kernel/tracing/trace | tail -10"; }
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
R '/interface bridge print'
echo "===== SERIAL ATTACH $(date -u +%FT%TZ) ====="
if lxc config device list xgser 2>/dev/null | grep -q 'owrt-serial'; then abort "owrt-serial device already attached" 3; fi
lxc config device add xgser owrt-serial unix-char source=/dev/ttyUSB2 path=/dev/ttyUSB2 || abort "lxc device add failed" 3
SERIAL_ATTACHED=1
lxc file push "$SER/owrt_check.sh" xgser/tmp/owrt_check.sh >/dev/null
lxc file push "$SER/owrt_cycle.sh" xgser/tmp/owrt_cycle.sh >/dev/null
lxc exec xgser -- sh /tmp/owrt_check.sh >/dev/null 2>&1; CHECK_RC=$?
echo "OWRT_CHECK_RC=$CHECK_RC"; [ "$CHECK_RC" = "0" ] || abort "OpenWrt console not ready" 4
echo "===== TRACE SETUP (before bridge) $(date -u +%FT%TZ) ====="
TRACE_PRE=$(python3 "$DB" --timeout 15 'grep -c "/sys/kernel/tracing" /proc/mounts' 2>/dev/null | tr -d '\r' | tail -1)
echo "TRACE_PRE_MOUNTED=$TRACE_PRE"
D 'mount -t tracefs nodev /sys/kernel/tracing 2>/dev/null; echo 0 > /sys/kernel/tracing/tracing_on; echo 0 > /sys/kernel/tracing/events/kprobes/enable 2>/dev/null; echo > /sys/kernel/tracing/kprobe_events 2>/dev/null; echo "p:ksan vfs_read" >> /sys/kernel/tracing/kprobe_events; echo 1 > /sys/kernel/tracing/events/kprobes/enable; echo 1 > /sys/kernel/tracing/tracing_on; echo > /sys/kernel/tracing/trace; cat /proc/version >/dev/null; echo 0 > /sys/kernel/tracing/tracing_on; echo -n SANITY_HITS=; grep -c ksan: /sys/kernel/tracing/trace; echo 0 > /sys/kernel/tracing/events/kprobes/enable; echo > /sys/kernel/tracing/kprobe_events; echo 0 > /sys/kernel/tracing/tracing_on; for p in "p:nls netlink_setsockopt opt=%x2 val=+0(%x3):u32 len=%x4" "p:bfr br_handle_frame" "p:mrcv br_multicast_rcv" "p:igmpn br_igmp_notify" "p:igmpa br_igmp_add"; do echo "$p" >> /sys/kernel/tracing/kprobe_events 2>/dev/null; done; echo "r:nlsr netlink_setsockopt ret=\$retval" >> /sys/kernel/tracing/kprobe_events 2>/dev/null; echo 1 > /sys/kernel/tracing/events/kprobes/enable; echo -n EN_KPROBES=; cat /sys/kernel/tracing/events/kprobes/enable; echo 1 > /sys/kernel/tracing/tracing_on; echo > /sys/kernel/tracing/trace; echo TRACE_READY; cat /sys/kernel/tracing/kprobe_events'
echo "===== BRIDGE CREATE $(date -u +%FT%TZ) ====="
R '/interface bridge add name=br-igmp igmp-snooping=yes protocol-mode=none'
R '/interface bridge port add bridge=br-igmp interface=ether3'
sleep 3
BRIDGE_CREATED=1
R '/interface bridge print detail'
R '/interface bridge port print detail'
R '/interface bridge host print detail'
D 'B2=$(pidof bridge2); echo B2PID=$B2; if [ -n "$B2" ]; then ls -l /proc/$B2/fd 2>/dev/null | head -20; fi; echo NETLINK; cat /proc/net/netlink'
CNT SUB
echo "===== CYCLE $(date -u +%FT%TZ) ====="
lxc exec xgser -- sh /tmp/owrt_cycle.sh "$HOLD" plain > "$SER/b4diag_cycle.log" 2>&1 &
SPID=$!
sleep 8
CNT C1A
R '/interface bridge mdb print detail'
sleep 4
CNT C1B
wait $SPID; SRC=$?
echo "SERIAL_RC=$SRC"
cat "$SER/b4diag_cycle.log"
sleep 2
CNT C1P1
R '/interface bridge mdb print detail'
sleep 4
CNT C1P2
echo "===== CLEANUP PHASE $(date -u +%FT%TZ) ====="
cleanup
D 'echo POST_CLEANUP; ps w | grep -E "nova/bin/(bridge2|net)" | grep -v grep; ls -d /sys/class/net/br* 2>/dev/null; echo NONE'
R '/interface bridge print'
R '/ip address print'
R '/system resource print'
ping -c 3 -W 2 -q "$BOARD" | tail -2
echo "RESULT B4DIAG_DONE $(date -u +%FT%TZ)"
flock -u 9
echo LOCK_RELEASED
