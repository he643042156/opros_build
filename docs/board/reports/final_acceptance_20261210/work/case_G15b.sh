#!/bin/bash
W=/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/realdevice_merge/staging/wp12/pon_campaign/final_acceptance_20261210_work
. "$W/lib.sh" G15_ftp_flow.txt
. "$HOME/.ros_env"
export ROS_HOST ROS_USER ROS_PASSWORD
( python3 "$W/ftp_client_probe.py" > "$W/misc/ftp_client.log" 2>&1 ) &
CPID=$!
sleep 6
D 'echo SAMPLE1; cat /proc/net/nf_conntrack 2>/dev/null | grep -E "dport=21 |sport=21 " || echo NO_CT'
D 'echo SAMPLE1; cat /proc/net/nf_conntrack_expect 2>/dev/null; echo EXPECT_LINES=$(wc -l < /proc/net/nf_conntrack_expect 2>/dev/null)'
R ':put "=== connection print detail ==="; /ip firewall connection print detail'
sleep 2
D 'echo SAMPLE2; cat /proc/net/nf_conntrack_expect 2>/dev/null; echo EXPECT_LINES=$(wc -l < /proc/net/nf_conntrack_expect 2>/dev/null)'
wait $CPID
echo '### client log:' >> "$T"
cat "$W/misc/ftp_client.log" >> "$T"
sleep 6
D 'echo AFTER_CLOSE; cat /proc/net/nf_conntrack_expect 2>/dev/null; echo EXPECT_LINES=$(wc -l < /proc/net/nf_conntrack_expect 2>/dev/null)'
D 'echo AFTER_CLOSE; cat /proc/net/nf_conntrack 2>/dev/null | grep -E "dport=21 |sport=21 " || echo NO_CT'
R ':put "=== resource ==="; /system resource print'
