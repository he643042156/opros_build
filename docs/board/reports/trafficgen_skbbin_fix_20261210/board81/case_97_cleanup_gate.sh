#!/bin/bash
set -u
W=/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/realdevice_merge/staging/wp12/pon_campaign/trafficgen_skbbin_fix_20261210_work/board81
T="$W/transcripts/BOOT81_export_stable.txt"
echo "### ---- cleanup gate C/D (60 s settle) ----" >> "$T"
"$W/roscli.sh" '/export' > "$W/exports/gate_c.rsc" 2>&1
echo "### C export-rc=$? utc=$(date -u +%FT%TZ)" >> "$T"
sleep 60
"$W/roscli.sh" '/export' > "$W/exports/gate_d.rsc" 2>&1
echo "### D export-rc=$? utc=$(date -u +%FT%TZ)" >> "$T"
tail -n +2 "$W/exports/gate_c.rsc" > "$W/exports/gate_c.body"
tail -n +2 "$W/exports/gate_d.rsc" > "$W/exports/gate_d.body"
cmp -s "$W/exports/gate_c.body" "$W/exports/gate_d.body" && echo "GATE_CD_DIFF=0" >> "$T" || echo "GATE_CD_DIFF=NONZERO" >> "$T"
sha256sum "$W/exports/gate_c.rsc" "$W/exports/gate_d.rsc" >> "$T"
