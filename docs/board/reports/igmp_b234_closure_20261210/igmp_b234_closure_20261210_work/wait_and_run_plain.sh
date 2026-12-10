#!/bin/bash
cd /home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/realdevice_merge/staging/wp12/pon_campaign/igmp_b234_closure_20261210_work
N=0
while [ $N -lt 120 ]; do
  N=$((N+1))
  if flock -n /home/free/xg-040g-md/fwdfast_rea/work/cli_test_726/.lock true 2>/dev/null; then
    TS=$(date -u +%Y%m%dT%H%M%SZ)
    echo "RUN_START $TS attempt=$N" > "logs/run_plain_auto_$TS.meta"
    MODE=plain CYCLES=1 HOLD=20 ./run_igmp_b234.sh > "logs/run_plain_auto_$TS.log" 2>&1
    RC=$?
    echo "RUN_RC=$RC" >> "logs/run_plain_auto_$TS.meta"
    if [ $RC -ne 8 ]; then echo "DONE rc=$RC log=logs/run_plain_auto_$TS.log"; exit 0; fi
    echo "LOST_RACE attempt=$N $(date -u +%FT%TZ)"
  fi
  sleep 15
done
echo "WAIT_TIMEOUT after $N iterations"
exit 1
