#!/bin/bash
W=/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/realdevice_merge/staging/wp12/pon_campaign/final_acceptance_20261210_work
. "$W/lib.sh" L2_broadcast_vs_multicast.txt
D 'mount -t tracefs nodev /sys/kernel/tracing 2>/dev/null; echo 0 > /sys/kernel/tracing/tracing_on; echo > /sys/kernel/tracing/kprobe_events; echo "p:mrcv br_multicast_rcv" >> /sys/kernel/tracing/kprobe_events; echo 1 > /sys/kernel/tracing/tracing_on; echo > /sys/kernel/tracing/trace; echo SETUP_MRCV; grep eth3 /proc/net/dev'
python3 - <<'PY'
import socket, time
s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
s.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
for i in range(100):
    s.sendto(b'B'*200, ('255.255.255.255', 9))
s.close()
print('BCAST_SENT 100')
PY
D 'echo AFTER_BCAST; grep eth3 /proc/net/dev; echo MRCV_BCAST=$(grep -c "mrcv:" /sys/kernel/tracing/trace)'
python3 - <<'PY'
import socket, struct
s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
s.setsockopt(socket.IPPROTO_IP, socket.IP_MULTICAST_IF, socket.inet_aton('192.168.50.112'))
for i in range(100):
    s.sendto(b'M'*200, ('239.50.13.99', 9))
s.close()
print('MCAST_SENT 100')
PY
D 'echo AFTER_MCAST; grep eth3 /proc/net/dev; echo MRCV_MCAST=$(grep -c "mrcv:" /sys/kernel/tracing/trace); echo TRACE_TAIL; grep "mrcv:" /sys/kernel/tracing/trace | tail -3; echo 0 > /sys/kernel/tracing/tracing_on; echo > /sys/kernel/tracing/kprobe_events; umount /sys/kernel/tracing 2>&1; echo CLEAN_DONE'
