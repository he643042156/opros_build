#!/bin/bash
# Boot #84 phase 2: bridge VLAN hardware offload gate.
# Positive: b84vl vlan-filtering=yes + lan2 pvid=10 + lan3 pvid=20;
# CLI H flag, /interface bridge vlan, dbgsh VTU/matrix/probe (PCR PORT_VLAN,
# PPBV1), broadcast counter differential. Negative: vlan-filtering=no.
# Cleanup: remove ports+bridge, VTU/matrix after removal.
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
	python3 "$DBG" --timeout 30 "$cmd" > "$BD/transcripts/$name.txt" 2>&1
	echo "dbg $name rc=$?"
}
cnt() {  # read lan2/lan3 tx counters via dbgsh
	dbg "$1" 'for i in lan2 lan3 lan4; do echo -n "$i tx_packets="; cat /sys/class/net/$i/statistics/tx_packets; echo -n "$i tx_bytes="; cat /sys/class/net/$i/statistics/tx_bytes; done'
}

echo "== phase 2: VLAN hw offload $(date -u +%FT%TZ) =="

# ---------------- positive configuration ----------------
cap vlan_add_bridge '/interface bridge add name=b84vl comment=boot84-vlan vlan-filtering=yes'
sleep 3
cap vlan_add_lan2 '/interface bridge port add bridge=b84vl interface=lan2 pvid=10'
sleep 2
cap vlan_add_lan3 '/interface bridge port add bridge=b84vl interface=lan3 pvid=20'
sleep 3
cap vlan_bridge_detail '/interface bridge print detail'
cap vlan_port_brief '/interface bridge port print'
cap vlan_port_detail '/interface bridge port print detail'
cap vlan_vlan_brief '/interface bridge vlan print'
cap vlan_vlan_detail '/interface bridge vlan print detail'

dbg vtu_positive 'cat /ros/sys/kernel/debug/en7581_gsw/vtu'
dbg matrix_positive 'head -25 /ros/sys/kernel/debug/en7581_gsw/matrix'
dbg probe_positive 'echo "r 0x2204" > /ros/sys/kernel/debug/en7581_gsw/probe; echo "r 0x2304" > /ros/sys/kernel/debug/en7581_gsw/probe; echo "r 0x4214" > /ros/sys/kernel/debug/en7581_gsw/probe; echo "r 0x4314" > /ros/sys/kernel/debug/en7581_gsw/probe; dmesg | grep "probe read" | tail -6'

# ---------------- broadcast counter differential (filtering on) ----------------
cnt vlan_cnt_on_before
cap vlan_tg_add '/tool traffic-generator stream add name=b84bc interface=lan2 packet-size=200 tx-size=200 mac-address=FF:FF:FF:FF:FF:FF'
sleep 2
cap vlan_tg_print '/tool traffic-generator stream print detail'
cap vlan_tg_start '/tool traffic-generator stream start [find name=b84bc]'
sleep 3
cap vlan_tg_stop '/tool traffic-generator stream stop [find name=b84bc]'
sleep 1
cap vlan_tg_stats '/tool traffic-generator stream print stats'
cnt vlan_cnt_on_after
cap vlan_tg_del '/tool traffic-generator stream remove [find name=b84bc]'

# ---------------- negative control: vlan-filtering=no ----------------
cap vlan_set_off '/interface bridge set b84vl vlan-filtering=no'
sleep 3
cap vlan_neg_bridge '/interface bridge print detail'
cap vlan_neg_port '/interface bridge port print detail'
cap vlan_neg_vlan '/interface bridge vlan print detail'
dbg vtu_negative 'cat /ros/sys/kernel/debug/en7581_gsw/vtu'
dbg matrix_negative 'head -25 /ros/sys/kernel/debug/en7581_gsw/matrix'
dbg probe_negative 'echo "r 0x2204" > /ros/sys/kernel/debug/en7581_gsw/probe; echo "r 0x2304" > /ros/sys/kernel/debug/en7581_gsw/probe; echo "r 0x4214" > /ros/sys/kernel/debug/en7581_gsw/probe; echo "r 0x4314" > /ros/sys/kernel/debug/en7581_gsw/probe; dmesg | grep "probe read" | tail -6'

cnt vlan_cnt_off_before
cap vlan_tg_add2 '/tool traffic-generator stream add name=b84bc2 interface=lan2 packet-size=200 tx-size=200 mac-address=FF:FF:FF:FF:FF:FF'
sleep 2
cap vlan_tg_start2 '/tool traffic-generator stream start [find name=b84bc2]'
sleep 3
cap vlan_tg_stop2 '/tool traffic-generator stream stop [find name=b84bc2]'
sleep 1
cap vlan_tg_stats2 '/tool traffic-generator stream print stats'
cnt vlan_cnt_off_after
cap vlan_tg_del2 '/tool traffic-generator stream remove [find name=b84bc2]'

# ---------------- cleanup ----------------
cap vlan_port_remove '/interface bridge port remove [find where bridge=b84vl]'
sleep 2
cap vlan_bridge_remove '/interface bridge remove [find where name=b84vl]'
sleep 3
cap vlan_post_bridge '/interface bridge print brief'
cap vlan_post_port '/interface bridge port print brief'
dbg vtu_after_cleanup 'cat /ros/sys/kernel/debug/en7581_gsw/vtu'
dbg matrix_after_cleanup 'head -25 /ros/sys/kernel/debug/en7581_gsw/matrix'

echo "== phase 2 done $(date -u +%FT%TZ) =="
