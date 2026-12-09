#!/bin/sh
# Boot #65 single-flight lock holder (external flock holder pattern).
L=/home/free/xg-040g-md/fwdfast_rea/work/cli_test_726/.lock
B=/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/realdevice_merge/staging/wp12/board65_winboxextras_20261208
mkdir -p "$B/00_preflight" /home/free/real/wp11/b65
exec 9>>"$L"
if ! flock -n 9; then
    echo "LOCK_BUSY" >&2
    exit 8
fi
echo "LOCKED_BY=$$ at $(date -u +%Y-%m-%dT%H:%M:%SZ) path=$L" > /home/free/real/wp11/b65/lock_holder.log
echo "$L" > /home/free/real/wp11/b65/lock_path.txt
echo "$$" > /home/free/real/wp11/b65/lock_holder.pid
exec sleep 14400
