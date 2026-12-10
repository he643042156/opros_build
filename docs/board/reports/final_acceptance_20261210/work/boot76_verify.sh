#!/bin/bash
W=/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/realdevice_merge/staging/wp12/pon_campaign/final_acceptance_20261210_work
T="$W/transcripts/BOOT76_verify.txt"
: > "$T"
echo "### Boot #76 post-boot verification $(date -u +%FT%TZ)" >> "$T"
echo "### CLI resource/identity/residue" >> "$T"
timeout 40 "$W/roscli.sh" ":put \"=== resource ===\"; /system resource print; :put \"=== identity ===\"; /system identity print; :put \"=== bridges ===\"; /interface bridge print; :put \"=== tst ifc ===\"; /interface print where name~\"tst-\"" >> "$T" 2>&1
echo "### rc=$?" >> "$T"
echo "### DBGSH memory/modules/cmdline" >> "$T"
python3 /home/free/xg-040g-md/bin/xg_dbgsh.py "cat /proc/version; echo MEM:; grep -E \"MemFree|MemAvailable|Slab|SUnreclaim\" /proc/meminfo; echo MODCOUNT:; wc -l < /proc/modules; echo CT:; cat /proc/sys/net/netfilter/nf_conntrack_helper /proc/sys/net/netfilter/nf_conntrack_acct; echo CMDLINE:; cat /proc/cmdline; echo PONCONF:; sha256sum /ros/ram/pon.conf" >> "$T" 2>&1
echo "### dbgsh-rc=$?" >> "$T"
ping -c 3 -W 1 192.168.50.136 >> "$T" 2>&1; echo "### ping-rc=$?" >> "$T"
cat "$T"
