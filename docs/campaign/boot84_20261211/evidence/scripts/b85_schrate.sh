#!/bin/bash
# Boot #85 sch_rate gate: official CLI queue type kind=rate (net on-demand
# insmod of net/sched/sch_rate.ko), simple queue attachment, tc qdisc evidence,
# removal.  Batched logins to respect RouterOS auth rate limits.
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

echo "== b85 sch_rate $(date -u +%FT%TZ) =="
sleep 2
cap b85_sr_add ':put "B84SR-A"; /queue type add name=b84rate kind=rate rate=10M; :delay 2s; /queue type print detail where name=b84rate; :put "B84SR-B"; /queue simple add name=b84q target=ether3 max-limit=1M/1M queue=b84rate/b84rate; :delay 2s; /queue simple print detail where name=b84q; :put "B84SR-C"'

dbg b85_sr_mod 'grep sch_rate /proc/modules; dmesg | grep -i sch_rate | tail -10'
dbg b85_sr_qdisc '/ros/sbin/tc qdisc show 2>&1 | head -100; echo ---; /ros/sbin/tc qdisc show 2>&1 | grep -i -B2 -A6 rate'
dbg b85_sr_crash 'dmesg | grep -cE "Oops|WARNING:|BUG:|Kernel panic"; wc -l /proc/modules'

sleep 5
cap b85_sr_clean ':put "B84SR-D"; /queue simple remove [find name=b84q]; :delay 1s; /queue type remove [find name=b84rate]; :delay 1s; :put "B84SR-E"; /queue simple print brief; /queue type print detail where name=b84rate; :put "B84SR-F"'
sleep 2
dbg b85_sr_after 'grep sch_rate /proc/modules; /ros/sbin/tc qdisc show 2>&1 | grep -ic rate; dmesg | grep -cE "Oops|WARNING:|BUG:|Kernel panic"'
echo "== b85 sch_rate done $(date -u +%FT%TZ) =="
