#!/bin/bash
# Boot #85 phase 1 (recovery rerun): baseline + LED deployment + serial arm test.
set -u
BD=/home/free/xg-040g-md/fwdfast_rea/git/opros_build/docs/campaign/boot84_20261211
DBG=/home/free/xg-040g-md/bin/xg_dbgsh.py
mkdir -p "$BD/transcripts" "$BD/exports" "$BD/evidence"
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

echo "== b85 phase 1 $(date -u +%FT%TZ) =="
cap b85_resource '/system resource print'
cap b85_routerboard '/system routerboard print'
cap b85_health '/system health print'
cap b85_iface '/interface print brief'
cap b85_ip '/ip address print'
ros '/export' > "$BD/exports/export_boot85.rsc" 2>&1
cp -f "$BD/exports/export_boot85.rsc" "$BD/transcripts/export_boot85.txt"

dbg b85_meminfo 'grep -E "MemFree|MemAvailable|SUnreclaim|Slab|SReclaimable" /proc/meminfo'
dbg b85_modules 'wc -l /proc/modules; cut -d" " -f1 /proc/modules | sort | tr "\n" " "'
dbg b85_crash 'dmesg | grep -cE "Oops|WARNING:|BUG:|Kernel panic"'
dbg b85_skb 'dmesg | grep -c "skb_bin: max frame length 65920"'
dbg b85_led 'grep -iE "ledgroup|leds-gpio" /proc/modules; ls /sys/class/leds/'
dbg b85_vtu_boot 'cat /ros/sys/kernel/debug/en7581_gsw/vtu'
dbg b85_debugfs 'mount | grep debugfs'

# LED deployment: leds-gpio is not auto-loaded; deliberate deployment insmod.
dbg b85_leds_insmod 'busybox insmod /ros/lib/modules/6.18.60/kernel/drivers/leds/leds-gpio.ko; echo rc=$?; ls /sys/class/leds/; grep leds_gpio /proc/modules'
dbg b85_arm_test 'setsid sh -c "i=0; while [ \$i -lt 3 ]; do echo ARMED_TEST_\$i; busybox cat /ros/sys/kernel/debug/en7581_gsw/vtu; sleep 1; i=\$((i+1)); done" > /dev/console 2>&1 < /dev/null & echo ARMED_STARTED'
echo "== b85 phase 1 done $(date -u +%FT%TZ) =="
