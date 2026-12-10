#!/bin/sh
set -u
stty -F /dev/ttyUSB2 115200 cs8 -parenb -cstopb raw -echo clocal -crtscts -hupcl
exec 3<>/dev/ttyUSB2
printf '\r' >&3
sleep 0.6
timeout 3 cat <&3 > /tmp/owrt_mp.txt 2>/dev/null
if ! grep -q 'root@OpenWrt' /tmp/owrt_mp.txt; then echo NOT_READY; cat /tmp/owrt_mp.txt; exit 9; fi
send() { printf '%s\r' "$1" >&3; sleep 0.35; }
send 'echo MODS; ls /lib/modules/4.4.60/ 2>/dev/null | grep -i -E "vxlan|l2tp|gre" || echo NO_MODS'
send 'echo OPKG; opkg list-installed 2>/dev/null | grep -i -E "vxlan|l2tp|gre" || echo NO_OPKG'
send 'echo ADDVX; ip link add name vxprobe type vxlan id 100 2>&1; ip link show vxprobe 2>/dev/null; ip link del vxprobe 2>/dev/null; echo VXPROBE_DONE'
send 'echo KVER; uname -r'
sleep 0.6
timeout 3 cat <&3 > /tmp/owrt_mp2.txt 2>/dev/null
echo =====PRE=====
cat /tmp/owrt_mp.txt
echo =====OUT=====
cat /tmp/owrt_mp2.txt
