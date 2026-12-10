#!/bin/bash
. "$(dirname "$0")/lib.sh" BOOT76_verify.txt
R ':put "=== BOOT76 resource ==="; /system resource print; /system identity print; :put "=== bridges ==="; /interface bridge print; :put "=== tst ifc ==="; /interface print where name~"tst-"'
D 'echo VERSION:; cat /proc/version; echo MEM:; grep -E "MemFree|MemAvailable|Slab|SUnreclaim" /proc/meminfo; echo MOD:; wc -l < /proc/modules; echo CT:; cat /proc/sys/net/netfilter/nf_conntrack_helper /proc/sys/net/netfilter/nf_conntrack_acct; echo CMDLINE_HOOKS:; grep -o "nf_conntrack.enable_hooks=1" /proc/cmdline || echo HOOKS_ARG_ABSENT; echo PONCONF:; sha256sum /ros/ram/pon.conf; echo CRASH:; dmesg | grep -icE "Oops|BUG:|Kernel panic|Call trace"; echo EXPECT:; wc -l < /proc/net/nf_conntrack_expect'
ping -c 3 -W 1 192.168.50.136 >> "$T" 2>&1
echo "### ping-rc=$?" >> "$T"
