#!/bin/sh
# Boot #59 single-flight lock holder (external flock holder pattern).
L=/home/free/xg-040g-md/fwdfast_rea/work/cli_test_726/.lock
exec 9>>"$L"
if ! flock -n 9; then
    echo "LOCK_BUSY" >&2
    exit 8
fi
echo "LOCKED_BY_$$ at $(date -u +%Y-%m-%dT%H:%M:%SZ)" \
    > /home/free/real/wp11/b59/lock_holder.log
exec sleep 14400
