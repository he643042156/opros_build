#!/bin/bash
# Boot #82 official-CLI acceptance for the iface-status F1/F2 wave.
# Assumes the board is already running the new FIT (Boot #82).  Read-only
# except the temporary api-service enable/disable needed for the protocol-level
# lan4 getall capture; both states are exported and the final export body is
# diffed against the settled pre-test export.
set -u
S=/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/realdevice_merge/staging/wp12/pon_campaign
B=$S/iface_status_fix_20261210_work
BD=$B/board82
BIN=/home/free/xg-040g-md/bin
DBG=$BIN/xg_dbgsh.py
. /home/free/.ros_env
export SSHPASS="$ROS_PASSWORD"

ros() {
	sshpass -e ssh -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null \
		-o ConnectTimeout=10 -o LogLevel=ERROR "$ROS_USER@$ROS_HOST" "$@"
}

mkdir -p "$BD/transcripts" "$BD/exports"
cap() {
	local name=$1; shift
	{
		echo "### $*"
		ros "$@"
		echo "### rc=$?"
	} > "$BD/transcripts/$name.txt" 2>&1
	echo "captured $name"
}

dbg() {
	local name=$1 cmd=$2
	python3 "$DBG" "$cmd" > "$BD/transcripts/$name.txt" 2>&1
	echo "dbgsh $name"
}

body() { grep -v '^#' "$1" 2>/dev/null; }

# ---------------------------------------------------------------- health
cap resource         '/system resource print'
cap routerboard      '/system routerboard print'
cap identity         '/system identity print'
cap ip_service_before '/ip service print'

grep -E "write-sect-since-reboot|write-sect-total" "$BD/transcripts/routerboard.txt"

dbg meminfo_before 'grep -E "MemFree|MemAvailable|SUnreclaim|Slab" /proc/meminfo'
dbg modules_before 'wc -l /proc/modules; uname -a; cat /proc/version'

# ------------------------------------------------------------ interface view
cap iface_detail     '/interface ethernet print detail'
for i in ether2 ether3 lan2 lan3 lan4 pon1; do
	cap "monitor_$i" "/interface ethernet monitor $i once"
done
cap iface_stats      '/interface ethernet print stats'

# --------------------------------- settling: wait for a stable export body
ros '/export' > "$BD/exports/export_settle_0.rsc" 2>&1
for n in 1 2 3 4; do
	sleep 40
	ros '/export' > "$BD/exports/export_settle_$n.rsc" 2>&1
	if diff -q <(body "$BD/exports/export_settle_0.rsc") \
	           <(body "$BD/exports/export_settle_$n.rsc") >/dev/null; then
		break
	fi
done
cp -f "$BD/exports/export_settle_$n.rsc" "$BD/exports/export_before.rsc"
cp -f "$BD/exports/export_before.rsc" "$BD/transcripts/export_before.txt"
echo "settled baseline = export_settle_$n.rsc"

# ------------------------------------------- protocol-level lan4 getall test
SVC=$(ros '/ip service print')
API_ENABLED=0
if echo "$SVC" | grep -qw api; then
	if echo "$SVC" | grep -w api | grep -q 'X'; then
		cap api_enable '/ip service enable api'
		API_ENABLED=1
		sleep 2
	fi
fi

if python3 "$B/scripts/ros_api_getall.py" --out "$BD/api_getall.json"; then
	echo "api capture done"
else
	echo "api capture failed (will still restore service state)"
fi

if [ "$API_ENABLED" = 1 ]; then
	cap api_disable '/ip service disable api'
	sleep 1
fi
cap ip_service_after '/ip service print'

# ------------------------------------------------------------------ cleanup
ros '/export' > "$BD/exports/export_after.rsc" 2>&1
cp -f "$BD/exports/export_after.rsc" "$BD/transcripts/export_after.txt"
dbg meminfo_after 'grep -E "MemFree|MemAvailable|SUnreclaim|Slab" /proc/meminfo'
dbg modules_after 'wc -l /proc/modules'
dbg dmesg_crash 'dmesg | grep -cE "Oops|BUG:|Kernel panic|Call trace" || true'

echo "=== export body diff ==="
if diff -u <(body "$BD/exports/export_before.rsc") \
           <(body "$BD/exports/export_after.rsc"); then
	echo "EXPORT_BODY_DIFF_0"
else
	echo "EXPORT_BODY_DIFF_NONZERO"
fi
