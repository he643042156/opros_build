#!/bin/sh
# Validated OpenWrt IGMP trigger (prep report 2026-12-10 §5.1/§5.4).
# $1 = hold seconds, $2 = plain|vlan
set -u
HOLD=${1:-20}
MODE=${2:-plain}
stty -F /dev/ttyUSB2 115200 cs8 -parenb -cstopb raw -echo clocal -crtscts -hupcl
exec 3<>/dev/ttyUSB2
printf '\r' >&3
sleep 0.6
timeout 3 cat <&3 > /tmp/owrt_pre_$MODE.txt 2>/dev/null
if ! grep -q 'root@OpenWrt' /tmp/owrt_pre_$MODE.txt; then
  echo OWRT_NOT_READY
  cat /tmp/owrt_pre_$MODE.txt
  exit 9
fi
send() { printf '%s\r' "$1" >&3; sleep 0.35; }
send 'echo IGMP_B234_BEGIN_'$MODE
send 'kill $(pgrep -f "iperf -s -u -B 239.254.0.99") 2>/dev/null; ip route del 239.254.0.99/32 dev eth4 2>/dev/null; true'
send 'echo CARRIER=$(cat /sys/class/net/eth4/carrier) SPEED=$(cat /sys/class/net/eth4/speed)'
if [ "$MODE" = "vlan" ]; then
  send 'ip link add link eth4 name eth4.10 type vlan id 10 2>/dev/null; ip addr add 192.168.99.2/24 dev eth4.10 2>/dev/null; ip link set eth4.10 up'
  send 'ip route add 239.254.0.99/32 dev eth4.10; ip route get 239.254.0.99'
  send 'iperf -s -u -B 239.254.0.99 -i 1 >/tmp/igmp_join.log 2>&1 & P=$!; echo IGMP_PID=$P'
else
  send 'ip route add 239.254.0.99/32 dev eth4; ip route get 239.254.0.99'
  send 'iperf -s -u -B 239.254.0.99 -i 1 >/tmp/igmp_join.log 2>&1 & P=$!; echo IGMP_PID=$P'
fi
echo "HOST_JOIN_SENT $(date -u +%FT%TZ)"
sleep 1.2
send 'echo MEMBERSHIP; cat /proc/net/igmp | grep -A2 eth4'
send 'echo IPERFLOG; head -6 /tmp/igmp_join.log'
sleep "$HOLD"
send 'echo LEAVE; kill $P 2>/dev/null; sleep 1; cat /proc/net/igmp | grep -A1 eth4'
if [ "$MODE" = "vlan" ]; then
  send 'ip route del 239.254.0.99/32 dev eth4.10 2>/dev/null; ip link set eth4.10 down 2>/dev/null; ip link del eth4.10 2>/dev/null; ip addr del 192.168.99.2/24 dev eth4 2>/dev/null; rm -f /tmp/igmp_join.log; echo IGMP_B234_END_'$MODE
else
  send 'ip route del 239.254.0.99/32 dev eth4 2>/dev/null; rm -f /tmp/igmp_join.log; echo IGMP_B234_END_'$MODE
fi
echo "HOST_LEAVE_SENT $(date -u +%FT%TZ)"
sleep 0.6
timeout 3 cat <&3 > /tmp/owrt_cycle_$MODE.txt 2>/dev/null
echo "=====PRE====="
cat /tmp/owrt_pre_$MODE.txt
echo "=====CYCLE====="
cat /tmp/owrt_cycle_$MODE.txt
