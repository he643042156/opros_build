#!/bin/bash
W=/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/realdevice_merge/staging/wp12/pon_campaign/final_acceptance_20261210_work
T="$W/transcripts/$1"; shift
: >> "$T"
R() {
  local cmd="$*" rc out attempt
  for attempt in 1 2 3; do
    echo "### $(date -u +%FT%TZ) CMD: $cmd" >> "$T"
    out=$("$W/roscli.sh" "$cmd" 2>&1); rc=$?
    printf '%s\n' "$out" >> "$T"
    echo "### rc=$rc" >> "$T"
    if [ "$rc" -ne 5 ]; then break; fi
    echo "### auth-retry $attempt" >> "$T"
    sleep 2
  done
  sleep 1
  return "$rc"
}
D() {
  echo "### $(date -u +%FT%TZ) DBGSH: $*" >> "$T"
  python3 /home/free/xg-040g-md/bin/xg_dbgsh.py --timeout "${DBGSH_TIMEOUT:-15}" "$*" >> "$T" 2>&1
  echo "### dbgsh-rc=$?" >> "$T"
  sleep 1
}
