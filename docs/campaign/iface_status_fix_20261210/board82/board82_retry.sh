#!/bin/bash
# Boot #82 consolidated retry: the first pass hit intermittent RouterOS SSH
# "Permission denied" on two rapid-fire sessions.  This pass opens fewer,
# paced sessions with retries, re-captures the missing read-only evidence and
# takes a clean before/after export pair around the API getall capture.
set -u
S=/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/realdevice_merge/staging/wp12/pon_campaign
B=$S/iface_status_fix_20261210_work
BD=$B/board82
. /home/free/.ros_env
export SSHPASS="$ROS_PASSWORD"

ros() {
	sshpass -e ssh -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null \
		-o ConnectTimeout=10 -o LogLevel=ERROR \
		-o PreferredAuthentications=password -o PubkeyAuthentication=no \
		-o NumberOfPasswordPrompts=1 "$ROS_USER@$ROS_HOST" "$@"
}

# Run one command string, retrying on the RouterOS SSH auth hiccup.
ros_r() {
	local cmd=$1 out=
	for i in 1 2 3 4 5 6; do
		sleep 4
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

mkdir -p "$BD/transcripts" "$BD/exports"

echo "== phase A: missing read-only commands =="
ros_r '/interface ethernet monitor pon1 once' > "$BD/transcripts/monitor_pon1.txt" 2>&1
echo "pon1 rc=$?"
ros_r '/interface ethernet print stats' > "$BD/transcripts/iface_stats.txt" 2>&1
echo "stats rc=$?"

echo "== phase B: clean export pair around the API getall =="
ros_r '/export' > "$BD/exports/export_before_retry.rsc" 2>&1
sleep 3
if python3 "$B/scripts/ros_api_getall.py" --out "$BD/api_getall.json"; then
	echo "api capture done"
else
	echo "api capture failed"
fi
ros_r '/export' > "$BD/exports/export_after_retry.rsc" 2>&1

body() { grep -v '^#' "$1" 2>/dev/null; }
echo "=== export body diff (retry pair) ==="
if diff -u <(body "$BD/exports/export_before_retry.rsc") \
           <(body "$BD/exports/export_after_retry.rsc"); then
	echo "EXPORT_BODY_DIFF_0"
else
	echo "EXPORT_BODY_DIFF_NONZERO"
fi
