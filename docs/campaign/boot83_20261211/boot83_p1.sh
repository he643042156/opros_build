#!/bin/bash
# Boot #83 phase 1: boot-health baseline + S-11 stats/detail + API getall
# + read-only slot/kallsyms + memory baseline.  Credentials from ~/.ros_env,
# never printed; SSHPASS used in-process only.
set -u
S=/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/realdevice_merge/staging/wp12/pon_campaign
BD=$S/boot83_20261211
BIN=/home/free/xg-040g-md/bin
DBG=$BIN/xg_dbgsh.py
API=$S/iface_status_fix_20261210_work/scripts/ros_api_getall.py
. /home/free/.ros_env
export SSHPASS="$ROS_PASSWORD"

ros() {
	sshpass -e ssh -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null \
		-o ConnectTimeout=10 -o LogLevel=ERROR \
		-o PreferredAuthentications=password -o PubkeyAuthentication=no \
		-o NumberOfPasswordPrompts=1 "$ROS_USER@$ROS_HOST" "$@"
}
ros_r() {
	local cmd=$1 out=
	for i in 1 2 3 4 5 6; do
		sleep 2
		out=$(ros "$cmd" 2>&1)
		if ! printf '%s' "$out" | grep -q "Permission denied"; then
			printf '%s\n' "$out"
			return 0
		fi
		echo "# retry $i: auth hiccup" >&2
	done
	printf '%s\n' "$out"
	return 1
}
cap() {
	local name=$1; shift
	{
		echo "### $*"
		ros_r "$@"
		echo "### rc=$?"
	} > "$BD/transcripts/$name.txt" 2>&1
	echo "captured $name"
}
dbg() {
	local name=$1 cmd=$2
	python3 "$DBG" --timeout 20 "$cmd" > "$BD/transcripts/$name.txt" 2>&1
	echo "dbg $name rc=$?"
}
body() { grep -v '^#' "$1" 2>/dev/null; }

echo "== phase 1: boot-health baseline $(date -u +%FT%TZ) =="
cap resource '/system resource print'
cap health '/system health print'
cap identity '/system identity print'
cap ip_service_before '/ip service print'
cap iface_stats '/interface ethernet print stats'
cap iface_detail '/interface ethernet print detail'
cap ethernet_print '/interface ethernet print'

ros_r '/export' > "$BD/exports/export_boot.rsc" 2>&1
cp -f "$BD/exports/export_boot.rsc" "$BD/transcripts/export_boot.txt"

dbg meminfo_boot 'grep -E "MemFree|MemAvailable|SUnreclaim|Slab|SReclaimable" /proc/meminfo'
dbg skbbin_lines 'dmesg | grep "skb_bin" | tail -30'
dbg dmesg_65920 'dmesg | grep -c "skb_bin: max frame length 65920"'
dbg dmesg_maxlen 'dmesg | grep -c "skb_bin: max frame length"'
dbg dmesg_crash 'dmesg | grep -cE "Oops|WARNING:|BUG:|Kernel panic"'
dbg modules 'wc -l /proc/modules; uname -a; cat /proc/version'
dbg kallsyms_slots 'grep -E "flush_vlan|self_test|set_bridge|set_mac" /proc/kallsyms | head -40'

# ---- protocol-level API getall (enable api only if currently disabled) ----
SVC=$(ros_r '/ip service print')
API_WAS_ENABLED=0
if printf '%s' "$SVC" | grep -qw api; then
	API_WAS_ENABLED=1
else
	cap api_enable '/ip service enable api'
	sleep 2
fi
python3 "$API" --out "$BD/api_getall.json" > "$BD/transcripts/api_getall_run.txt" 2>&1
echo "api helper rc=$?" >> "$BD/transcripts/api_getall_run.txt"
if [ "$API_WAS_ENABLED" = 0 ]; then
	cap api_disable '/ip service disable api'
fi
cap ip_service_after '/ip service print'
sleep 2

echo "== phase 1 done $(date -u +%FT%TZ) =="
