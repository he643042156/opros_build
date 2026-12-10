#!/bin/bash
# 清理 + 终态门：移除全部 tst-slab-* 测试对象，export 前后配置体 diff，write-sect 0/0。
. "$(dirname "$0")/lib.sh" BOOT77_cleanup.txt
R ':put "=== cleanup ==="; /interface bridge port remove [find interface=ether3]; /interface bridge remove [find name~"tst-slab"]; /interface eoip remove [find name~"tst-slab"]; /interface gre remove [find name~"tst-slab"]; /interface ipip remove [find name~"tst-slab"]; /queue type remove [find name~"tst-slab"]; /interface pptp-client remove [find name~"tst-slab"]; /ip firewall filter remove [find comment~"tst-slab"]'
R ':put "=== residual scan ==="; /interface print where name~"tst-"; /interface bridge print; /queue type print where name~"tst-"; /ip firewall filter print where comment~"tst-"; /interface pptp-client print'
R ':put "=== resource ==="; /system resource print'
D 'echo MEM; grep -E "MemFree|MemAvailable|Slab|SUnreclaim" /proc/meminfo; echo MODS; wc -l < /proc/modules; echo CT; cat /proc/sys/net/netfilter/nf_conntrack_count; echo EXPECT; wc -l < /proc/net/nf_conntrack_expect; echo CRASH; dmesg | grep -icE "Oops|BUG:|Kernel panic|Call trace"; echo TG; grep -c traffic_gen /proc/modules'
"$W/roscli.sh" '/export' > "$W/exports/export_after.rsc" 2>&1
tail -n +2 "$W/exports/export_before.rsc" > "$W/exports/export_before.body" 2>/dev/null || true
tail -n +2 "$W/exports/export_after.rsc"  > "$W/exports/export_after.body"  2>/dev/null || true
cmp -s "$W/exports/export_before.body" "$W/exports/export_after.body" && echo "EXPORT_BODY_DIFF=0" >> "$T" || echo "EXPORT_BODY_DIFF=NONZERO" >> "$T"
ping -c 3 -W 1 192.168.50.136 >> "$T" 2>&1
echo "### ping-rc=$?" >> "$T"
