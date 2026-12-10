#!/bin/sh
# OpenWrt VXLAN software-port IGMP trigger (inner vx99 over eth4 underlay).
set -u
HOLD=${1:-20}
stty -F /dev/ttyUSB2 115200 cs8 -parenb -cstopb raw -echo clocal -crtscts -hupcl
exec 3<>/dev/ttyUSB2
printf '\r' >&3
sleep 0.6
timeout 3 cat <&3 > /tmp/owrt_vpre.txt 2>/dev/null
if ! grep -q 'root@OpenWrt' /tmp/owrt_vpre.txt; then
  echo OWRT_NOT_READY
  cat /tmp/owrt_vpre.txt
  exit 9
fi
send() { printf '%s\r' "$1" >&3; sleep 0.35; }
send 'echo IGMP_B234_VXLAN_BEGIN'
send 'kill $(pgrep -f "iperf -s -u -B 239.254.0.99") 2>/dev/null; ip route del 239.254.0.99/32 dev vx99 2>/dev/null; ip link del vx99 2>/dev/null; ip addr del 192.168.99.2/24 dev eth4 2>/dev/null; true'
send 'ip addr add 192.168.99.2/24 dev eth4; ip link set eth4 up; echo ETH4ADDR_DONE'
send 'ip link add vx99 type vxlan id 100 dstport 4789 remote 192.168.99.1 local 192.168.99.2 dev eth4; ip addr add 10.99.0.3/24 dev vx99; ip link set vx99 up; ip route add 239.254.0.99/32 dev vx99; ip route get 239.254.0.99'
send 'ping -c 2 -W 1 192.168.99.1; echo PING_RC=$?'
send 'iperf -s -u -B 239.254.0.99 -i 1 >/tmp/igmp_join.log 2>&1 & P=$!; echo IGMP_PID=$P'
echo "HOST_JOIN_SENT $(date -u +%FT%TZ)"
sleep 1.2
send 'echo MEMBERSHIP; cat /proc/net/igmp | grep -A2 vx99'
send 'echo DEVVX; grep vx99 /proc/net/dev'
send 'echo IPERFLOG; head -6 /tmp/igmp_join.log'
sleep "$HOLD"
send 'echo LEAVE; kill $P 2>/dev/null; sleep 1; cat /proc/net/igmp | grep -A1 vx99'
send 'ip route del 239.254.0.99/32 dev vx99 2>/dev/null; ip link del vx99 2>/dev/null; ip addr del 192.168.99.2/24 dev eth4 2>/dev/null; rm -f /tmp/igmp_join.log; echo IGMP_B234_VXLAN_END'
echo "HOST_LEAVE_SENT $(date -u +%FT%TZ)"
sleep 0.6
timeout 3 cat <&3 > /tmp/owrt_vcycle.txt 2>/dev/null
echo "=====PRE====="
cat /tmp/owrt_vpre.txt
echo "=====CYCLE====="
cat /tmp/owrt_vcycle.txt
