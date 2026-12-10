#!/bin/bash
W=/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/realdevice_merge/staging/wp12/pon_campaign/final_acceptance_20261210_work
. "$W/lib.sh" IGMP_b2b5_probe3.txt
D 'mount -t tracefs nodev /sys/kernel/tracing 2>/dev/null; echo 0 > /sys/kernel/tracing/tracing_on; echo > /sys/kernel/tracing/kprobe_events; echo "p:mrcv br_multicast_rcv" >> /sys/kernel/tracing/kprobe_events; echo "p:m4rcv br_multicast_ipv4_rcv" >> /sys/kernel/tracing/kprobe_events; echo "p:igmpn br_igmp_notify" >> /sys/kernel/tracing/kprobe_events; echo "p:igmpa br_igmp_add" >> /sys/kernel/tracing/kprobe_events; echo "r:igmpar br_igmp_add ret=\$retval" >> /sys/kernel/tracing/kprobe_events 2>/dev/null; echo 1 > /sys/kernel/tracing/tracing_on; echo > /sys/kernel/tracing/trace; echo SETUP; cat /sys/kernel/tracing/kprobe_events'
D 'echo ETH3_T0; grep "eth3:" /proc/net/dev; echo ETH4_T0; grep "eth4:" /proc/net/dev'
( "$W/mcast_join" 239.50.13.1 18 > "$W/misc/igmp_tool3.log" 2>&1 ) &
CPID=$!
sleep 2
D 'echo ETH3_T2; grep "eth3:" /proc/net/dev; echo C2; echo M=$(grep -c "mrcv:" /sys/kernel/tracing/trace); echo M4=$(grep -c "m4rcv:" /sys/kernel/tracing/trace); echo N=$(grep -c "igmpn:" /sys/kernel/tracing/trace); echo A=$(grep -c "igmpa:" /sys/kernel/tracing/trace)'
sleep 3
D 'echo ETH3_T5; grep "eth3:" /proc/net/dev; echo C5; echo M=$(grep -c "mrcv:" /sys/kernel/tracing/trace); echo M4=$(grep -c "m4rcv:" /sys/kernel/tracing/trace); echo N=$(grep -c "igmpn:" /sys/kernel/tracing/trace); echo A=$(grep -c "igmpa:" /sys/kernel/tracing/trace)'
R ':put "=== MDB detail during ==="; /interface bridge mdb print detail; :put "=== igmp sys ==="; /interface bridge print detail'
sleep 4
D 'echo TRACE_TAIL; grep -E "mrcv:|m4rcv:|igmpn:|igmpa:|igmpar:" /sys/kernel/tracing/trace | tail -15; echo COUNTS; echo M=$(grep -c "mrcv:" /sys/kernel/tracing/trace); echo N=$(grep -c "igmpn:" /sys/kernel/tracing/trace)'
wait $CPID
cat "$W/misc/igmp_tool3.log" >> "$T"
sleep 3
D 'echo ETH3_AFTER; grep "eth3:" /proc/net/dev; echo CF; echo M=$(grep -c "mrcv:" /sys/kernel/tracing/trace); echo M4=$(grep -c "m4rcv:" /sys/kernel/tracing/trace); echo N=$(grep -c "igmpn:" /sys/kernel/tracing/trace); echo A=$(grep -c "igmpa:" /sys/kernel/tracing/trace); echo R=$(grep -c "igmpar:" /sys/kernel/tracing/trace); echo TRACE_LAST; grep -E "igmpar:" /sys/kernel/tracing/trace | tail -4; echo 0 > /sys/kernel/tracing/tracing_on; echo > /sys/kernel/tracing/kprobe_events; umount /sys/kernel/tracing 2>&1; echo CLEAN_DONE'
