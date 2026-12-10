#!/bin/sh
# Diagnostic OpenWrt IGMP trigger: captures eth4 TX counters around join/leave.
set -u
HOLD=${1:-20}
stty -F /dev/ttyUSB2 115200 cs8 -parenb -cstopb raw -echo clocal -crtscts -hupcl
exec 3<>/dev/ttyUSB2
printf '\r' >&3
sleep 0.6
timeout 3 cat <&3 > /tmp/owrt_dpre.txt 2>/dev/null
if ! grep -q 'root@OpenWrt' /tmp/owrt_dpre.txt; then
  echo OWRT_NOT_READY
  cat /tmp/owrt_dpre.txt
  exit 9
fi
send() { printf '%s\r' "$1" >&3; sleep 0.35; }
send 'echo IGMP_B234_DIAG_BEGIN'
send 'kill $(pgrep -f "iperf -s -u -B 239.254.0.99") 2>/dev/null; ip route del 239.254.0.99/32 dev eth4 2>/dev/null; true'
send 'echo DEVBEFORE; grep eth4 /proc/net/dev'
send 'ip route add 239.254.0.99/32 dev eth4; ip route get 239.254.0.99'
send 'iperf -s -u -B 239.254.0.99 -i 1 >/tmp/igmp_join.log 2>&1 & P=$!; echo IGMP_PID=$P'
echo "HOST_JOIN_SENT $(date -u +%FT%TZ)"
sleep 1.2
send 'echo DEVAFTERJOIN; grep eth4 /proc/net/dev'
send 'echo MEMBERSHIP; cat /proc/net/igmp | grep -A2 eth4'
send 'echo IPERFLOG; head -6 /tmp/igmp_join.log'
sleep "$HOLD"
send 'echo LEAVE; kill $P 2>/dev/null; sleep 1; cat /proc/net/igmp | grep -A1 eth4'
send 'echo DEVAFTERLEAVE; grep eth4 /proc/net/dev'
send 'ip route del 239.254.0.99/32 dev eth4 2>/dev/null; rm -f /tmp/igmp_join.log; echo IGMP_B234_DIAG_END'
echo "HOST_LEAVE_SENT $(date -u +%FT%TZ)"
sleep 0.6
timeout 3 cat <&3 > /tmp/owrt_dcycle.txt 2>/dev/null
echo "=====PRE====="
cat /tmp/owrt_dpre.txt
echo "=====CYCLE====="
cat /tmp/owrt_dcycle.txt
