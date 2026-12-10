#!/bin/sh
# Post-run OpenWrt cleanup verification
set -u
stty -F /dev/ttyUSB2 115200 cs8 -parenb -cstopb raw -echo clocal -crtscts -hupcl
exec 3<>/dev/ttyUSB2
printf '\r' >&3
sleep 0.6
timeout 3 cat <&3 > /tmp/owrt_fpre.txt 2>/dev/null
if ! grep -q 'root@OpenWrt' /tmp/owrt_fpre.txt; then echo OWRT_FINAL_NOT_READY; cat /tmp/owrt_fpre.txt; exit 9; fi
send() { printf '%s\r' "$1" >&3; sleep 0.35; }
send 'echo IGMP_B234_FINAL_CHECK'
send 'echo ROUTE; ip route get 239.254.0.99'
send 'echo IGMP; cat /proc/net/igmp | grep -A1 eth4'
send 'echo TMPFILES; ls /tmp | grep -i -E "igmp|iperf" || echo NONE'
send 'echo VLANIF; ip link show eth4.10 2>/dev/null || echo NO_ETH4_10'
send 'echo IPADDR; ip -4 addr show dev eth4 | grep inet || echo NO_IPV4_ON_ETH4'
sleep 0.6
timeout 3 cat <&3 > /tmp/owrt_final_cycle.txt 2>/dev/null
echo =====PRE=====
cat /tmp/owrt_fpre.txt
echo =====FINAL=====
cat /tmp/owrt_final_cycle.txt
