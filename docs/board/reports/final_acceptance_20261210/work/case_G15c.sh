#!/bin/bash
W=/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/realdevice_merge/staging/wp12/pon_campaign/final_acceptance_20261210_work
. "$W/lib.sh" G15_ftp_flow2.txt
. "$HOME/.ros_env"
export ROS_HOST ROS_USER ROS_PASSWORD
R ':put "=== STEP1 add ct-enable rule ==="; /ip firewall filter add chain=forward action=accept connection-bytes=0-1000000 comment=tst-ct-enable; :put "=== STEP2 filter print ==="; /ip firewall filter print detail where comment=tst-ct-enable; :put "=== STEP3 service-port after enable ==="; /ip firewall service-port print'
D 'echo CT_STAT; cat /proc/net/stat/nf_conntrack | head -2; echo COUNT=$(cat /proc/sys/net/netfilter/nf_conntrack_count)'
( python3 "$W/ftp_client_probe.py" > "$W/misc/ftp_client2.log" 2>&1 ) &
CPID=$!
sleep 6
D 'echo SAMPLE1; cat /proc/net/nf_conntrack 2>/dev/null | grep -E "dport=21 |sport=21 " || echo NO_CT'
D 'echo SAMPLE1; cat /proc/net/nf_conntrack_expect 2>/dev/null; echo EXPECT_LINES=$(wc -l < /proc/net/nf_conntrack_expect 2>/dev/null)'
R ':put "=== connection print detail during flow ==="; /ip firewall connection print detail'
sleep 2
D 'echo SAMPLE2; cat /proc/net/nf_conntrack_expect 2>/dev/null; echo EXPECT_LINES=$(wc -l < /proc/net/nf_conntrack_expect 2>/dev/null)'
wait $CPID
echo '### client log:' >> "$T"
cat "$W/misc/ftp_client2.log" >> "$T"
sleep 6
D 'echo AFTER_CLOSE; cat /proc/net/nf_conntrack_expect 2>/dev/null; echo EXPECT_LINES=$(wc -l < /proc/net/nf_conntrack_expect 2>/dev/null)'
D 'echo AFTER_CLOSE; cat /proc/net/nf_conntrack 2>/dev/null | grep -E "dport=21 |sport=21 " || echo NO_CT'
R ':put "=== STEP4 remove ct-enable rule ==="; /ip firewall filter remove [find comment=tst-ct-enable]; :put "=== STEP5 filter after ==="; /ip firewall filter print where comment=tst-ct-enable; :put "=== STEP6 service-port final ==="; /ip firewall service-port print; :put "=== STEP7 resource ==="; /system resource print'
