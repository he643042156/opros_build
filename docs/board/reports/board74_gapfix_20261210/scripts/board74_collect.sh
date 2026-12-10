#!/bin/bash
# W-INTEG Boot #74 read-only machine-gate collector (R-05: /proc,/sys,dmesg only).
set -u
DBG=/home/free/xg-040g-md/bin/xg_dbgsh.py
OUT=${1:-/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/realdevice_merge/staging/wp12/pon_campaign/gapfix_integ_20261210_work/board74/gates.txt}
: > "$OUT"
run() {
  echo "### $1" >> "$OUT"
  python3 "$DBG" --board 192.168.50.136 --port 2222 --timeout 20 "$1" >> "$OUT" 2>&1
  echo >> "$OUT"
}
run 'cat /proc/version'
run 'cat /proc/modules'
run 'cat /proc/sys/net/netfilter/nf_conntrack_helper; cat /proc/sys/net/netfilter/nf_conntrack_acct'
run 'cat /proc/net/ip_tables_targets'
run 'cat /proc/net/ip_tables_matches'
run 'cat /proc/net/arpn'
run 'cat /sys/kernel/boot_part_size; echo; ls /sys/class/net/*/ros_prbs 2>&1'
run 'cat /sys/class/mtd/mtd0/written_sectors 2>&1'
run 'dmesg | grep -E "ros_prov|Unknown symbol|BUG:|Oops|Call trace|Kernel panic" | tail -40'
run 'dmesg | grep -c "compat: insmod /"'
run 'ls -l /dev/appmark /dev/pptp /dev/sstp /dev/ppp 2>&1'
run 'cat /proc/net/nf_conntrack_expect 2>&1 | head -5'
cat "$OUT"
