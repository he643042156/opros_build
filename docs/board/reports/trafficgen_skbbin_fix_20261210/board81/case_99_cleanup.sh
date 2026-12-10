#!/bin/bash
# Boot #81 cleanup/gates: second export body diff, residual scan, write-sect.
set -u
W=/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/realdevice_merge/staging/wp12/pon_campaign/trafficgen_skbbin_fix_20261210_work/board81
T="$W/transcripts/BOOT81_cleanup.txt"
: >> "$T"
R() {
  local cmd="$*" rc out
  echo "### $(date -u +%FT%TZ) CMD: $cmd" >> "$T"
  out=$("$W/roscli.sh" "$cmd" 2>&1); rc=$?
  printf "%s
" "$out" >> "$T"
  echo "### rc=$rc" >> "$T"
  sleep 1
  return "$rc"
}
D() {
  echo "### $(date -u +%FT%TZ) DBGSH: $*" >> "$T"
  python3 /home/free/xg-040g-md/bin/xg_dbgsh.py --timeout "${DBGSH_TIMEOUT:-25}" "$*" >> "$T" 2>&1
  echo "### dbgsh-rc=$?" >> "$T"
  sleep 1
}
"$W/roscli.sh" '/export' > "$W/exports/export_after.rsc" 2>&1
echo "### export-rc=$?" >> "$T"
tail -n +2 "$W/exports/export_before.rsc" > "$W/exports/export_before.body" 2>/dev/null || true
tail -n +2 "$W/exports/export_after.rsc"  > "$W/exports/export_after.body"  2>/dev/null || true
cmp -s "$W/exports/export_before.body" "$W/exports/export_after.body" && echo "EXPORT_BODY_DIFF=0" >> "$T" || echo "EXPORT_BODY_DIFF=NONZERO" >> "$T"
R ':put "=== residual scan ==="; /interface print where name~"tst-"; /interface bridge print; /queue type print where name~"tst-"; /ip firewall filter print where comment~"tst-"; /interface pptp-client print'
R ':put "=== resource ==="; /system resource print'
D 'echo FINAL_MEM; grep -E "MemFree|MemAvailable|Slab|SUnreclaim" /proc/meminfo; echo FINAL_MODS; wc -l < /proc/modules; echo FINAL_SKB65920; dmesg | grep -c "skb_bin: max frame length 65920"; echo FINAL_SKBBIN; dmesg | grep -E "skb_bin"; echo FINAL_CRASH; dmesg | grep -icE "Oops|BUG:|Kernel panic|Call trace"'
ping -c 3 -W 1 192.168.50.136 >> "$T" 2>&1
echo "### ping-rc=$?" >> "$T"
