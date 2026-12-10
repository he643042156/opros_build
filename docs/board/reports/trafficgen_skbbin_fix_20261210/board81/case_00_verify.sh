#!/bin/bash
# Boot #81: baseline + /export trigger (traffic_gen load) + slab gates.
set -u
W=/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/realdevice_merge/staging/wp12/pon_campaign/trafficgen_skbbin_fix_20261210_work/board81
T="$W/transcripts/BOOT81_verify.txt"
: >> "$T"
R() {
  local cmd="$*" rc out attempt
  for attempt in 1 2 3; do
    echo "### $(date -u +%FT%TZ) CMD: $cmd" >> "$T"
    out=$("$W/roscli.sh" "$cmd" 2>&1); rc=$?
    printf "%s
" "$out" >> "$T"
    echo "### rc=$rc" >> "$T"
    [ "$rc" -ne 5 ] && break
    echo "### auth-retry $attempt" >> "$T"
    sleep 2
  done
  sleep 1
  return "$rc"
}
D() {
  echo "### $(date -u +%FT%TZ) DBGSH: $*" >> "$T"
  python3 /home/free/xg-040g-md/bin/xg_dbgsh.py --timeout "${DBGSH_TIMEOUT:-25}" "$*" >> "$T" 2>&1
  echo "### dbgsh-rc=$?" >> "$T"
  sleep 1
}
R ':put "=== BOOT81 resource ==="; /system resource print'
R ':put "=== interfaces ==="; /interface print'
D 'echo MEM; grep -E "MemFree|MemAvailable|Slab|SUnreclaim" /proc/meminfo; echo MODS; wc -l < /proc/modules; echo TG; grep -c traffic_gen /proc/modules; echo SKBBIN_DMESG; dmesg | grep -E "skb_bin"; echo CRASH; dmesg | grep -icE "Oops|BUG:|Kernel panic|Call trace"'
echo "### ---- TRIGGER /export (loads traffic_gen) ----" >> "$T"
"$W/roscli.sh" '/export' > "$W/exports/export_before.rsc" 2>&1
echo "### export-rc=$?" >> "$T"
echo "### TRIGGER_UTC=$(date -u +%FT%TZ)" >> "$T"
sleep 10
D 'echo S1_MEM; grep -E "MemFree|MemAvailable|Slab|SUnreclaim" /proc/meminfo; echo S1_MODS; wc -l < /proc/modules; echo S1_TG; grep -c traffic_gen /proc/modules; echo S1_SKBBIN; dmesg | grep -E "skb_bin"'
sleep 50
D 'echo S2_MEM; grep -E "MemFree|MemAvailable|Slab|SUnreclaim" /proc/meminfo; echo S2_MODS; wc -l < /proc/modules; echo S2_TG; grep -c traffic_gen /proc/modules; echo S2_SKBBIN; dmesg | grep -E "skb_bin"; echo S2_CRASH; dmesg | grep -icE "Oops|BUG:|Kernel panic|Call trace"'
D 'echo S3_DMESG_LAST; dmesg | tail -30; echo S3_SKB65920; dmesg | grep -c "skb_bin: max frame length 65920"'
R ':put "=== write-sect ==="; /system routerboard print'
ping -c 3 -W 1 192.168.50.136 >> "$T" 2>&1
echo "### ping-rc=$?" >> "$T"
