#!/bin/bash
# Boot #77 启动后健康 + P0-1 conntrack 默认启用验证（不添加任何 CLI 规则）
. "$(dirname "$0")/lib.sh" BOOT77_verify.txt
R ':put "=== BOOT77 resource ==="; /system resource print'
R ':put "=== CT print (no rules yet) ==="; /ip firewall connection tracking print'
R ':put "=== filter rules ==="; /ip firewall filter print'
R ':put "=== service-port ==="; /ip firewall service-port print'
R ':put "=== interfaces ==="; /interface print'
D 'echo CMDLINE:; cat /proc/cmdline; echo; echo HOOKS_ARG:; grep -o "nf_conntrack.enable_hooks=1" /proc/cmdline || echo HOOKS_ARG_ABSENT; echo CTCOUNT:; cat /proc/sys/net/netfilter/nf_conntrack_count; echo NFCT_LINES:; wc -l < /proc/net/nf_conntrack; echo EXPECT:; wc -l < /proc/net/nf_conntrack_expect; echo MEM:; grep -E "MemFree|MemAvailable|Slab|SUnreclaim" /proc/meminfo; echo MODS:; wc -l < /proc/modules; echo TG:; grep -c traffic_gen /proc/modules; echo CRASH:; dmesg | grep -icE "Oops|BUG:|Kernel panic|Call trace"'
"$W/roscli.sh" '/export' > "$W/exports/export_before.rsc" 2>&1
ping -c 3 -W 1 192.168.50.136 >> "$T" 2>&1
echo "### ping-rc=$?" >> "$T"
