#!/bin/bash
# Boot #85 VLAN gate (safe order): negative (vlan-filtering off) -> positive
# (enable filtering with ports present, sub2 then per-VID replay).  The guest
# autonomous VTU loop is armed by the caller and writes to /dev/console so the
# evidence survives even if the management path is cut.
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

echo "== b85 VLAN $(date -u +%FT%TZ) =="
sleep 2
cap b85_vl_phase ':put "B84VL-A"; /interface bridge add name=b84vl comment=boot84-vlan; :delay 2s; /interface bridge port add bridge=b84vl interface=lan2 pvid=10; :delay 1s; /interface bridge port add bridge=b84vl interface=lan3 pvid=20; :delay 2s; :put "B84VL-B"; /interface bridge print detail; /interface bridge port print; /interface bridge vlan print detail; :put "B84VL-C"; /interface bridge set b84vl vlan-filtering=yes; :delay 4s; :put "B84VL-D"; /interface bridge print detail; /interface bridge port print detail; /interface bridge vlan print detail; :put "B84VL-E"'

sleep 2
dbg b85_vl_vtu 'cat /ros/sys/kernel/debug/en7581_gsw/vtu'
dbg b85_vl_matrix 'head -14 /ros/sys/kernel/debug/en7581_gsw/matrix'
dbg b85_vl_probe 'mount | grep debugfs; mount -o remount,rw /ros/sys/kernel/debug; echo rc=$?; echo "r 0x2204" > /ros/sys/kernel/debug/en7581_gsw/probe; echo "r 0x2304" > /ros/sys/kernel/debug/en7581_gsw/probe; echo "r 0x2214" > /ros/sys/kernel/debug/en7581_gsw/probe; echo "r 0x2314" > /ros/sys/kernel/debug/en7581_gsw/probe; dmesg | grep "probe read" | tail -4'
dbg b85_vl_crash 'dmesg | grep -cE "Oops|WARNING:|BUG:|Kernel panic"; wc -l /proc/modules'

sleep 2
cap b85_vl_clean ':put "B84VL-F"; /interface bridge port remove [find where bridge=b84vl]; :delay 2s; /interface bridge remove [find where name=b84vl]; :delay 3s; /interface bridge print brief; /interface bridge port print brief; :put "B84VL-G"'
sleep 2
dbg b85_vl_vtu_post 'cat /ros/sys/kernel/debug/en7581_gsw/vtu; head -10 /ros/sys/kernel/debug/en7581_gsw/matrix'
dbg b85_vl_crash2 'dmesg | grep -cE "Oops|WARNING:|BUG:|Kernel panic"'
echo "== b85 VLAN done $(date -u +%FT%TZ) =="
