#!/bin/bash
# Boot #86 terminal clean state verification: write-sect, clean config/export
# diff vs clean Boot #85 baseline, residue scan, memory guards, LED state, ping.
set -u
BD=/home/free/xg-040g-md/fwdfast_rea/git/opros_build/docs/campaign/boot84_20261211
DBG=/home/free/xg-040g-md/bin/xg_dbgsh.py
. /home/free/.ros_env
export SSHPASS="$ROS_PASSWORD"

ros() {
	timeout 60 sshpass -e ssh -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null \
		-o ConnectTimeout=10 -o LogLevel=ERROR \
		-o PreferredAuthentications=password -o PubkeyAuthentication=no \
		-o NumberOfPasswordPrompts=1 "$ROS_USER@$ROS_HOST" "$@"
}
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
	python3 "$DBG" --timeout 30 "$cmd" > "$BD/transcripts/$name.txt" 2>&1
	echo "dbg $name rc=$?"
}

echo "== b86 final $(date -u +%FT%TZ) =="
sleep 2
cap b86_resource '/system resource print'
cap b86_residue ':put "B86-A"; /interface bridge print brief; /interface bridge port print brief; /queue simple print brief; /queue type print detail where name~"b84"; /tool traffic-generator stream print detail; :put "B86-B"'
ros '/export' > "$BD/exports/export_final86.rsc" 2>&1
cp -f "$BD/exports/export_final86.rsc" "$BD/transcripts/export_final86.txt"
diff -u "$BD/exports/export_boot85.rsc" "$BD/exports/export_final86.rsc" > "$BD/exports/export_diff86.txt" 2>&1
echo "export_diff_bytes=$(wc -c < "$BD/exports/export_diff86.txt")"

dbg b86_mem 'grep -E "MemFree|MemAvailable|SUnreclaim|Slab|SReclaimable" /proc/meminfo'
dbg b86_crash 'dmesg | grep -cE "Oops|WARNING:|BUG:|Kernel panic"'
dbg b86_skb 'dmesg | grep -c "skb_bin: max frame length 65920"'
dbg b86_modules 'wc -l /proc/modules; cut -d" " -f1 /proc/modules | sort | tr "\n" " "'
dbg b86_led 'grep -iE "ledgroup|leds-gpio" /proc/modules; ls /sys/class/leds/'
dbg b86_vtu 'cat /ros/sys/kernel/debug/en7581_gsw/vtu; head -8 /ros/sys/kernel/debug/en7581_gsw/matrix'

echo "== ping =="
ping -c 3 -W 2 192.168.50.136 | tail -2
echo "== tcp8291 =="
timeout 4 bash -c 'echo > /dev/tcp/192.168.50.136/8291' && echo TCP8291_OPEN || echo TCP8291_CLOSED
echo "== b86 final done $(date -u +%FT%TZ) =="
