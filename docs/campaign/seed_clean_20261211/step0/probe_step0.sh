#!/bin/bash
# STEP 0: read-only board check for seed_clean_20261211 (Boot #86 live).
# Single flight: flock cli_test_726/.lock for the whole probe set; releases on exit.
set -u
S=/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/realdevice_merge/staging/wp12/pon_campaign
BD=$S/seed_clean_20261211/step0
LOCK=/home/free/xg-040g-md/fwdfast_rea/work/cli_test_726/.lock
DBG=/home/free/xg-040g-md/bin/xg_dbgsh.py
. /home/free/.ros_env
export SSHPASS="$ROS_PASSWORD"
mkdir -p "$BD"
: > "$BD/probe_meta.txt"

exec 9>>"$LOCK"
if ! flock -w 60 9; then
  echo "LOCK_TIMEOUT" | tee -a "$BD/probe_meta.txt" >&2
  exit 3
fi
echo "lock_acquired=$(date -Is)" >> "$BD/probe_meta.txt"

CMD=':put "__S0B1__";/ip address print detail;:put "__S0B2__";/ip dhcp-client print detail;:put "__S0B3__";/ip route print detail;:put "__S0B4__";/system identity print;:put "__S0B5__";/ip ssh print;:put "__S0B6__";/ip service print detail;:put "__S0B7__";/interface print detail;:put "__S0B8__";/system logging action print detail;:put "__S0B9__";/system resource irq rps print detail;:put "__S0B10__";/export;:put "__S0END__"'

timeout 150 sshpass -e ssh -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null \
  -o ConnectTimeout=10 -o LogLevel=ERROR \
  -o PreferredAuthentications=password -o PubkeyAuthentication=no \
  -o NumberOfPasswordPrompts=1 "$ROS_USER@$ROS_HOST" "$CMD" \
  > "$BD/board_routeros_step0_raw.txt" 2>&1
echo "routeros_probe_rc=$?" >> "$BD/probe_meta.txt"

python3 "$DBG" --timeout 25 'cat /proc/cmdline; echo ---ADDR---; ip -4 addr show 2>/dev/null || ifconfig -a; echo ---ROUTE---; ip route 2>/dev/null || cat /proc/net/route; echo ---END---' \
  > "$BD/board_dbgsh_step0_raw.txt" 2>&1
echo "dbgsh_probe_rc=$?" >> "$BD/probe_meta.txt"

echo "lock_released=$(date -Is)" >> "$BD/probe_meta.txt"
echo "PROBE_DONE"
