#!/bin/bash
set -u
W=/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/realdevice_merge/staging/wp12/pon_campaign/trafficgen_skbbin_fix_20261210_work/board81
T="$W/transcripts/BOOT81_export_stable.txt"
: >> "$T"
"$W/roscli.sh" '/export' > "$W/exports/stable_a.rsc" 2>&1
echo "### A export-rc=$? utc=$(date -u +%FT%TZ)" >> "$T"
"$W/roscli.sh" '/interface bridge print; /interface bridge port print' >> "$T" 2>&1
sleep 30
"$W/roscli.sh" '/export' > "$W/exports/stable_b.rsc" 2>&1
echo "### B export-rc=$? utc=$(date -u +%FT%TZ)" >> "$T"
"$W/roscli.sh" '/interface bridge print; /interface bridge port print' >> "$T" 2>&1
tail -n +2 "$W/exports/stable_a.rsc" > "$W/exports/stable_a.body"
tail -n +2 "$W/exports/stable_b.rsc" > "$W/exports/stable_b.body"
cmp -s "$W/exports/stable_a.body" "$W/exports/stable_b.body" && echo "STABLE_EXPORT_DIFF=0" >> "$T" || echo "STABLE_EXPORT_DIFF=NONZERO" >> "$T"
