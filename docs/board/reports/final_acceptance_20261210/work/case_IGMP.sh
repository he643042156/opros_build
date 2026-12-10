#!/bin/bash
W=/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/realdevice_merge/staging/wp12/pon_campaign/final_acceptance_20261210_work
. "$W/lib.sh" IGMP_b2b5.txt
D 'mount -t tracefs nodev /sys/kernel/tracing 2>/dev/null; echo 0 > /sys/kernel/tracing/tracing_on; echo > /sys/kernel/tracing/kprobe_events; echo "p:igmpn br_igmp_notify" >> /sys/kernel/tracing/kprobe_events 2>/dev/null || echo "p:igmpn bridge2:br_igmp_notify" >> /sys/kernel/tracing/kprobe_events; echo "p:igmpa br_igmp_add" >> /sys/kernel/tracing/kprobe_events 2>/dev/null || echo "p:igmpa bridge2:br_igmp_add" >> /sys/kernel/tracing/kprobe_events; echo "r:igmpar br_igmp_add ret=\$retval" >> /sys/kernel/tracing/kprobe_events 2>/dev/null; echo 1 > /sys/kernel/tracing/tracing_on; echo > /sys/kernel/tracing/trace; echo SETUP_DONE; cat /sys/kernel/tracing/kprobe_events'
( "$W/mcast_join" 239.50.13.1 20 > "$W/misc/igmp_tool.log" 2>&1 ) &
CPID=$!
sleep 4
ip maddr show dev ens18 > "$W/misc/ip_maddr_join.txt" 2>&1
D 'echo SAMPLE1; echo N=$(grep -c "igmpn:" /sys/kernel/tracing/trace); echo A=$(grep -c "igmpa:" /sys/kernel/tracing/trace); echo R=$(grep -c "igmpar:" /sys/kernel/tracing/trace); grep -E "igmpn:|igmpa:|igmpar:" /sys/kernel/tracing/trace | tail -10'
R ':put "=== MDB during join ==="; /interface bridge mdb print; :put "=== bridge print detail ==="; /interface bridge print detail'
sleep 2
D 'echo SAMPLE2; echo N=$(grep -c "igmpn:" /sys/kernel/tracing/trace); echo A=$(grep -c "igmpa:" /sys/kernel/tracing/trace); echo R=$(grep -c "igmpar:" /sys/kernel/tracing/trace)'
wait $CPID
echo '### tool log:' >> "$T"
cat "$W/misc/igmp_tool.log" >> "$T"
sleep 4
D 'echo AFTER_LEAVE; echo N=$(grep -c "igmpn:" /sys/kernel/tracing/trace); echo A=$(grep -c "igmpa:" /sys/kernel/tracing/trace); echo R=$(grep -c "igmpar:" /sys/kernel/tracing/trace); grep -E "igmpar:" /sys/kernel/tracing/trace | tail -6; grep -E "igmpn:" /sys/kernel/tracing/trace | tail -6'
R ':put "=== MDB after leave ==="; /interface bridge mdb print; :put "=== log tail ==="; /log print'
D 'echo CLEAN; echo 0 > /sys/kernel/tracing/tracing_on; echo > /sys/kernel/tracing/kprobe_events; umount /sys/kernel/tracing 2>&1; echo KPROBE_CLEAN_DONE'
