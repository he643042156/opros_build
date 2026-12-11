#!/bin/bash
set -u
BD=/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/realdevice_merge/staging/wp12/pon_campaign/seed_clean_20261211/step0
LOCK=/home/free/xg-040g-md/fwdfast_rea/work/cli_test_726/.lock
. /home/free/.ros_env
export SSHPASS="$ROS_PASSWORD"
exec 9>>"$LOCK"
flock -w 60 9 || { echo LOCK_TIMEOUT; exit 3; }
CMD=':put "__S0C1__";/system logging print detail;:put "__S0C2__";/ip settings print;:put "__S0C3__";/ipv6 settings print;:put "__S0C4__";/system routerboard print;:put "__S0C5__";/system resource print;:put "__S0CEND__"'
timeout 120 sshpass -e ssh -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null -o ConnectTimeout=10 -o LogLevel=ERROR -o PreferredAuthentications=password -o PubkeyAuthentication=no -o NumberOfPasswordPrompts=1 "$ROS_USER@$ROS_HOST" "$CMD" > "$BD/board_routeros_step0b_raw.txt" 2>&1
echo "probe2_rc=$?" >> "$BD/probe_meta.txt"
echo PROBE2_DONE
