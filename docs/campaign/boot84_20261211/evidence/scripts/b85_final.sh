#!/bin/bash
# Boot #85 final: write-sect, memory guards, cleanup/export diff, residue, ping.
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

echo "== b85 final $(date -u +%FT%TZ) =="
sleep 2
cap b85_final_resource '/system resource print'
cap b85_final_rb '/system routerboard print'
cap b85_final_residue ':put "B84FIN-A"; /interface bridge print brief; /interface bridge port print brief; /queue simple print brief; /queue type print detail where name=b84rate; /tool traffic-generator stream print detail; :put "B84FIN-B"'
ros '/export' > "$BD/exports/export_final85.rsc" 2>&1
cp -f "$BD/exports/export_final85.rsc" "$BD/transcripts/export_final85.txt"
diff -u "$BD/exports/export_boot85.rsc" "$BD/exports/export_final85.rsc" > "$BD/exports/export_diff85.txt" 2>&1
echo "export_diff_bytes=$(wc -c < "$BD/exports/export_diff85.txt")"

dbg b85_final_mem 'grep -E "MemFree|MemAvailable|SUnreclaim|Slab|SReclaimable" /proc/meminfo'
dbg b85_final_crash 'dmesg | grep -cE "Oops|WARNING:|BUG:|Kernel panic"'
dbg b85_final_skb 'dmesg | grep -c "skb_bin: max frame length 65920"'
dbg b85_final_modules 'wc -l /proc/modules'
dbg b85_final_led 'ls /sys/class/leds/; grep -iE "ledgroup|leds_gpio" /proc/modules'

echo "== ping =="
ping -c 3 -W 2 192.168.50.136 | tail -2
echo "== tcp8291 =="
timeout 4 bash -c 'echo > /dev/tcp/192.168.50.136/8291' && echo TCP8291_OPEN || echo TCP8291_CLOSED
echo "== b85 final done $(date -u +%FT%TZ) =="
