#!/bin/bash
# Boot #84 phase 1: boot baseline, interfaces, write-sect, memory, modules,
# LED/module deployment state, VTU baseline. Credentials from ~/.ros_env,
# never printed; SSHPASS in-process only.
set -u
BD=/home/free/xg-040g-md/fwdfast_rea/git/opros_build/docs/campaign/boot84_20261211
BIN=/home/free/xg-040g-md/bin
DBG=$BIN/xg_dbgsh.py
mkdir -p "$BD/transcripts" "$BD/exports" "$BD/evidence"
. /home/free/.ros_env
export SSHPASS="$ROS_PASSWORD"

ros() {
	timeout 60 sshpass -e ssh -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null \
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
	python3 "$DBG" --timeout 25 "$cmd" > "$BD/transcripts/$name.txt" 2>&1
	echo "dbg $name rc=$?"
}

echo "== phase 1: boot baseline $(date -u +%FT%TZ) =="
cap resource '/system resource print'
cap health '/system health print'
cap identity '/system identity print'
cap routerboard '/system routerboard print'
cap ip_service '/ip service print'
cap iface_print '/interface print brief'
cap iface_detail '/interface ethernet print detail'
cap iface_stats '/interface ethernet print stats'
cap bridge_pre '/interface bridge print brief'
cap bridge_port_pre '/interface bridge port print brief'

ros_r '/export' > "$BD/exports/export_boot.rsc" 2>&1
cp -f "$BD/exports/export_boot.rsc" "$BD/transcripts/export_boot.txt"

dbg meminfo_boot 'grep -E "MemFree|MemAvailable|SUnreclaim|Slab|SReclaimable" /proc/meminfo'
dbg skbbin_lines 'dmesg | grep "skb_bin" | tail -30'
dbg dmesg_65920 'dmesg | grep -c "skb_bin: max frame length 65920"'
dbg dmesg_maxlen 'dmesg | grep -c "skb_bin: max frame length"'
dbg dmesg_crash 'dmesg | grep -cE "Oops|WARNING:|BUG:|Kernel panic"'
dbg version 'uname -a; cat /proc/version'
dbg modules 'wc -l /proc/modules; cut -d" " -f1 /proc/modules | sort | tr "\n" " "'
dbg modules_led 'grep -iE "ledgroup|leds-gpio|sch_rate" /proc/modules; dmesg | grep -iE "ledgroup|leds-gpio|led_class" | tail -20'
dbg leds_sysfs 'ls -la /sys/class/leds/ 2>&1'
dbg vtudbg_ls 'ls -la /ros/sys/kernel/debug/en7581_gsw/ 2>&1'
dbg vtu_boot 'cat /ros/sys/kernel/debug/en7581_gsw/vtu 2>&1 | head -30'
dbg dbgfs_mount 'mount | grep debugfs'

echo "== phase 1 done $(date -u +%FT%TZ) =="
