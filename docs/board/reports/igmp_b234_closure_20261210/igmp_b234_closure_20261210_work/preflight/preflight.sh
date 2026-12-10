#!/bin/bash
set -u
W=/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/realdevice_merge/staging/wp12/pon_campaign/igmp_b234_closure_20261210_work
RS=/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/realdevice_merge/staging/wp12/pon_campaign/final_acceptance_20261210_work/roscli.sh
DB=/home/free/xg-040g-md/bin/xg_dbgsh.py
T=$W/preflight/preflight.txt
: > "$T"
R() {
  local cmd="$*" rc out attempt
  for attempt in 1 2 3; do
    echo "### $(date -u +%FT%TZ) CMD: $cmd" >> "$T"
    out=$(timeout 40 "$RS" "$cmd" 2>&1); rc=$?
    printf '%s\n' "$out" >> "$T"
    echo "### rc=$rc" >> "$T"
    if [ "$rc" -ne 5 ]; then break; fi
    echo "### auth-retry $attempt" >> "$T"
    sleep 2
  done
  return 0
}
D() {
  echo "### $(date -u +%FT%TZ) DBGSH: $*" >> "$T"
  python3 "$DB" --timeout "${DBGSH_TIMEOUT:-20}" "$*" >> "$T" 2>&1
  echo "### dbgsh-rc=$?" >> "$T"
}
cd /home/free/xg-040g-md/fwdfast_rea
exec 9>>work/cli_test_726/.lock
if ! flock -n 9; then echo LOCK_BUSY; exit 8; fi
echo LOCK_HELD | tee -a "$T"
D 'echo MACMAP; for i in 0 1 2 3 4 5; do echo -n eth$i=; cat /sys/class/net/eth$i/address; echo -n " car="; cat /sys/class/net/eth$i/carrier 2>/dev/null; echo -n " spd="; cat /sys/class/net/eth$i/speed 2>/dev/null; echo -n " oper="; cat /sys/class/net/eth$i/operstate; echo -n " ifidx="; cat /sys/class/net/eth$i/ifindex; done; echo; echo DEV; grep -E "eth[0-5]:" /proc/net/dev; echo PSB2; ps w | grep -E "nova/bin/(bridge2|net)" | grep -v grep; echo BRDIRS; ls -d /sys/class/net/*/bridge 2>/dev/null; echo NONE'
R '/interface print detail'
R '/interface ethernet print detail'
R '/interface ethernet monitor ether2 once; :put ===; /interface ethernet monitor ether3 once; :put ===; /interface ethernet monitor lan2 once; :put ===; /interface ethernet monitor lan3 once; :put ===; /interface ethernet monitor lan4 once'
R '/ip address print detail; /ip route print detail'
R '/system resource print'
R '/export'
echo DONE | tee -a "$T"
flock -u 9
echo LOCK_RELEASED | tee -a "$T"
