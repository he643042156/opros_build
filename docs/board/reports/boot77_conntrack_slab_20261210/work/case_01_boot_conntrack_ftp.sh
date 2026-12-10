#!/bin/bash
# P0-1 功能验证：boot 默认启用 conntrack 挂钩后，未加任何 CLI 规则时的真实 FTP 流 + helper 自动附着
. "$(dirname "$0")/lib.sh" BOOT77_conntrack_ftp.txt
. "$HOME/.ros_env"
export ROS_HOST ROS_USER ROS_PASSWORD
( python3 "$W/ftp_client_probe.py" > "$W/misc/ftp_client.log" 2>&1 ) &
CPID=$!
sleep 6
D 'echo SAMPLE1; cat /proc/net/nf_conntrack 2>/dev/null | grep -E "dport=21 |sport=21 " || echo NO_CT; echo CTCOUNT=$(cat /proc/sys/net/netfilter/nf_conntrack_count)'
D 'echo SAMPLE1; cat /proc/net/nf_conntrack_expect 2>/dev/null; echo EXPECT_LINES=$(wc -l < /proc/net/nf_conntrack_expect 2>/dev/null)'
R ':put "=== connection print detail (during hold) ==="; /ip firewall connection print detail'
sleep 2
D 'echo SAMPLE2; cat /proc/net/nf_conntrack_expect 2>/dev/null; echo EXPECT_LINES=$(wc -l < /proc/net/nf_conntrack_expect 2>/dev/null)'
wait $CPID
echo '### client log:' >> "$T"
cat "$W/misc/ftp_client.log" >> "$T"
sleep 6
D 'echo AFTER_CLOSE; cat /proc/net/nf_conntrack_expect 2>/dev/null; echo EXPECT_LINES=$(wc -l < /proc/net/nf_conntrack_expect 2>/dev/null); echo CTCOUNT=$(cat /proc/sys/net/netfilter/nf_conntrack_count)'
D 'echo AFTER_CLOSE; cat /proc/net/nf_conntrack 2>/dev/null | grep -E "dport=21 |sport=21 " || echo NO_CT'
R ':put "=== tracking after close ==="; /ip firewall connection tracking print'
R ':put "=== resource ==="; /system resource print'
