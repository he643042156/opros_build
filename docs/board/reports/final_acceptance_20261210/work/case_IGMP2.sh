#!/bin/bash
W=/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/realdevice_merge/staging/wp12/pon_campaign/final_acceptance_20261210_work
. "$W/lib.sh" IGMP_b2b5_retry.txt
R ':put "=== querier on ==="; /interface bridge set br-igmp multicast-querier=yes; :delay 2s; /interface bridge print detail; :put "=== lan3 stats before ==="; /interface ethernet print stats where name=lan3'
D 'echo DEV_BEFORE; cat /proc/net/dev | grep -E "eth[0-5]:"'
D 'mount -t tracefs nodev /sys/kernel/tracing 2>/dev/null; echo 0 > /sys/kernel/tracing/tracing_on; echo > /sys/kernel/tracing/kprobe_events; echo "p:igmpn br_igmp_notify" >> /sys/kernel/tracing/kprobe_events; echo "p:igmpa br_igmp_add" >> /sys/kernel/tracing/kprobe_events; echo "r:igmpar br_igmp_add ret=\$retval" >> /sys/kernel/tracing/kprobe_events 2>/dev/null; echo 1 > /sys/kernel/tracing/tracing_on; echo > /sys/kernel/tracing/trace; echo SETUP_DONE'
( "$W/mcast_join" 239.50.13.1 22 > "$W/misc/igmp_tool2.log" 2>&1 ) &
CPID=$!
sleep 5
D 'echo DEV_DURING; cat /proc/net/dev | grep -E "eth[0-5]:"; echo COUNTS; echo N=$(grep -c "igmpn:" /sys/kernel/tracing/trace); echo A=$(grep -c "igmpa:" /sys/kernel/tracing/trace); echo R=$(grep -c "igmpar:" /sys/kernel/tracing/trace)'
R ':put "=== MDB during ==="; /interface bridge mdb print; :put "=== lan3 stats during ==="; /interface ethernet print stats where name=lan3'
sleep 3
D 'echo DEV_DURING2; cat /proc/net/dev | grep -E "eth[0-5]:"; echo COUNTS2; echo N=$(grep -c "igmpn:" /sys/kernel/tracing/trace); echo A=$(grep -c "igmpa:" /sys/kernel/tracing/trace); echo R=$(grep -c "igmpar:" /sys/kernel/tracing/trace)'
wait $CPID
echo '### tool log:' >> "$T"; cat "$W/misc/igmp_tool2.log" >> "$T"
sleep 4
D 'echo DEV_AFTER; cat /proc/net/dev | grep -E "eth[0-5]:"; echo COUNTS_FINAL; echo N=$(grep -c "igmpn:" /sys/kernel/tracing/trace); echo A=$(grep -c "igmpa:" /sys/kernel/tracing/trace); echo R=$(grep -c "igmpar:" /sys/kernel/tracing/trace); echo 0 > /sys/kernel/tracing/tracing_on; echo > /sys/kernel/tracing/kprobe_events; umount /sys/kernel/tracing 2>&1; echo CLEAN_DONE'
R ':put "=== MDB after leave ==="; /interface bridge mdb print; :put "=== lan3 stats after ==="; /interface ethernet print stats where name=lan3'
