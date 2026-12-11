#!/bin/bash
# Boot #83 phase 3: 4-slot consumer paths.
# (a) set_bridge: create bridge + add lan3, observe, remove, cleanup.
# (b) set_mac: set a test MAC on ether3 (+0x68 validate+store), restore.
# (c) flush_vlan/self_test: registered-present via kallsyms only (phase 1),
#     no destructive exercise.
set -u
S=/home/free/xg-040g-md/fwdfast_rea/work/fwdfast_kmod/realdevice_merge/staging/wp12/pon_campaign
BD=$S/boot83_20261211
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

echo "== phase 3: 4-slot consumer paths $(date -u +%FT%TZ) =="

# ---------------- (a) set_bridge: bridge + lan3 ----------------
cap p3_bridge_pre '/interface bridge print brief'
cap p3_bridge_port_pre '/interface bridge port print brief'
cap p3_bridge_add '/interface bridge add name=b83br comment=boot83-test'
sleep 2
cap p3_bridge_port_add '/interface bridge port add bridge=b83br interface=lan3'
sleep 3
cap p3_bridge_print '/interface bridge print detail'
cap p3_bridge_port_print '/interface bridge port print detail'
cap p3_bridge_host '/interface bridge host print'
sleep 3
cap p3_bridge_port_remove '/interface bridge port remove [find where bridge=b83br]'
sleep 2
cap p3_bridge_remove '/interface bridge remove [find where name=b83br]'
sleep 2
cap p3_bridge_post '/interface bridge print brief'
cap p3_bridge_port_post '/interface bridge port print brief'

# ---------------- (b) set_mac on ether3 ----------------
cap p3_mac_pre '/interface ethernet get ether3 mac-address'
ORIG_MAC=$(ros_r '/interface ethernet get ether3 mac-address' | tail -1 | tr -d '\r[:space:]')
echo "orig mac len=${#ORIG_MAC}"
cap p3_mac_set '/interface ethernet set ether3 mac-address=02:1B:83:00:00:83'
sleep 2
cap p3_mac_after_set '/interface ethernet get ether3 mac-address'
cap p3_mac_set2 '/interface ethernet set ether3 mac-address=02:1B:83:00:00:84'
sleep 2
cap p3_mac_after_set2 '/interface ethernet get ether3 mac-address'
if [ -n "$ORIG_MAC" ]; then
	cap p3_mac_restore "/interface ethernet set ether3 mac-address=$ORIG_MAC"
	sleep 2
fi
cap p3_mac_after_restore '/interface ethernet get ether3 mac-address'
cap p3_mac_verify '/interface ethernet print detail where name=ether3'

echo "== phase 3 done $(date -u +%FT%TZ) =="
