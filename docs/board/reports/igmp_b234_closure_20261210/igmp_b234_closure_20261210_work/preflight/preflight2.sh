#!/bin/bash
set -u
W=/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/realdevice_merge/staging/wp12/pon_campaign/igmp_b234_closure_20261210_work
RS=/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/realdevice_merge/staging/wp12/pon_campaign/final_acceptance_20261210_work/roscli.sh
T=$W/preflight/preflight2.txt
: > "$T"
R() {
  local cmd="$*" rc out attempt
  for attempt in 1 2 3; do
    echo "### $(date -u +%FT%TZ) CMD: $cmd" >> "$T"
    out=$(timeout 40 "$RS" "$cmd" 2>&1); rc=$?
    printf '%s\n' "$out" >> "$T"
    echo "### rc=$rc" >> "$T"
    if [ "$rc" -ne 5 ]; then break; fi
    sleep 2
  done
  return 0
}
cd /home/free/xg-040g-md/fwdfast_rea
exec 9>>work/cli_test_726/.lock
if ! flock -n 9; then echo LOCK_BUSY; exit 8; fi
echo LOCK_HELD | tee -a "$T"
R '/interface ethernet monitor ether2 once'
R '/interface ethernet monitor ether3 once'
R '/interface ethernet monitor lan2 once'
R '/interface ethernet monitor lan3 once'
R '/interface ethernet monitor lan4 once'
R '/ip neighbor print detail'
R '/ipv6 neighbor print detail'
R '/ipv6 address print detail'
R '/interface print stats detail'
R '/interface ethernet print stats'
echo DONE | tee -a "$T"
flock -u 9
echo LOCK_RELEASED | tee -a "$T"
